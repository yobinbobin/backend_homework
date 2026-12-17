using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Npgsql;

var builder = WebApplication.CreateBuilder(args);
var connection = Environment.GetEnvironmentVariable("FLEET_DB") ??
    throw new InvalidOperationException("Set FLEET_DB to a dedicated PostgreSQL database.");
builder.Services.AddSingleton(NpgsqlDataSource.Create(connection));
var app = builder.Build();

await using (var db = await app.Services.GetRequiredService<NpgsqlDataSource>().OpenConnectionAsync())
{
    await using var migration = await db.BeginTransactionAsync();
    // Prevent simultaneous DDL when two instances start with the same database.
    await using (var lockSchema = new NpgsqlCommand("SELECT pg_advisory_xact_lock(1837401)", db, migration))
        await lockSchema.ExecuteNonQueryAsync();
    using var file = Assembly.GetExecutingAssembly().GetManifestResourceStream("Booking.schema.sql")!;
    using var reader = new StreamReader(file);
    await using var schema = new NpgsqlCommand(await reader.ReadToEndAsync(), db, migration);
    await schema.ExecuteNonQueryAsync();
    await migration.CommitAsync();
}

app.MapGet("/health", () => Results.Ok(new { status = "ok" }));
app.MapGet("/bays/{bay}/bookings", async (string bay, NpgsqlDataSource source, CancellationToken ct) =>
{
    if (!Rules.ValidId(bay)) return Results.BadRequest(new { error = "invalid_bay" });
    await using var cmd = source.CreateCommand("""
        SELECT job_id, start_min, end_min FROM bookings WHERE bay=$1 ORDER BY start_min,job_id
        """);
    cmd.Parameters.AddWithValue(bay);
    await using var rows = await cmd.ExecuteReaderAsync(ct);
    var list = new List<Slot>();
    while (await rows.ReadAsync(ct)) list.Add(new(rows.GetString(0), rows.GetInt32(1), rows.GetInt32(2)));
    return Results.Ok(list);
});
app.MapPost("/bays/{bay}/bookings", async (string bay, Batch body, HttpRequest http,
    NpgsqlDataSource source, CancellationToken ct) =>
{
    var token = http.Headers["Idempotency-Key"].ToString();
    var items = body.Jobs;
    if (!Rules.ValidId(bay) || !Rules.ValidId(token) || items is null ||
        items.Length is < 1 or > 100 || items.Any(x => x is null || !Rules.ValidId(x.Id) ||
        !Rules.ValidWindow(x.Start, x.End)) ||
        items.Select(x => x.Id).Distinct().Count()!=items.Length)
        return Results.BadRequest(new { error = "invalid_batch_or_key" });
    var sorted = items.OrderBy(x => x.Start).ThenBy(x => x.End).ThenBy(x => x.Id, StringComparer.Ordinal).ToArray();
    if (sorted.Zip(sorted.Skip(1)).Any(pair => pair.First.End > pair.Second.Start))
        return Results.BadRequest(new { error = "overlap_inside_batch" });
    var hash = Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(JsonSerializer.Serialize(sorted))));
    await using var db = await source.OpenConnectionAsync(ct);
    await using var tx = await db.BeginTransactionAsync(System.Data.IsolationLevel.ReadCommitted, ct);
    await using (var make = BookingSql.Query(db, tx, "INSERT INTO bays(id) VALUES ($1) ON CONFLICT DO NOTHING", bay))
        await make.ExecuteNonQueryAsync(ct);
    // All writers take exactly one bay lock before evaluating any conflict.
    _ = await BookingSql.LockBay(db, tx, bay, ct);
    await using (var prior = BookingSql.Query(db, tx, "SELECT fingerprint FROM requests WHERE bay=$1 AND token=$2", bay, token))
    {
        if (await prior.ExecuteScalarAsync(ct) is string saved)
            return saved == hash ? Results.Ok(new { booked = sorted.Length, replay = true })
                                 : Results.Conflict(new { error = "key_reused_with_different_batch" });
    }
    await using (var insert = BookingSql.Query(db, tx, "INSERT INTO requests VALUES ($1,$2,$3)", bay, token, hash))
        await insert.ExecuteNonQueryAsync(ct);
    foreach (var s in sorted)
    {
        await using var conflict = BookingSql.Query(db, tx, """
            SELECT EXISTS (SELECT 1 FROM bookings WHERE bay=$1 AND
              (job_id=$2 OR (start_min < $3 AND end_min > $4)))
            """, bay, s.Id, s.End, s.Start);
        if ((bool)(await conflict.ExecuteScalarAsync(ct))!)
            return Results.Conflict(new { error = "occupied_or_duplicate", job = s.Id });
        await using var insert = BookingSql.Query(db, tx, "INSERT INTO bookings(bay,token,job_id,start_min,end_min) VALUES ($1,$2,$3,$4,$5)", bay, token,s.Id,s.Start,s.End);
        await insert.ExecuteNonQueryAsync(ct);
    }
    await tx.CommitAsync(ct);
    return Results.Json(new { booked = sorted.Length, replay = false },statusCode:201);
});
BookingMutations.Map(app);
await app.RunAsync();

record Slot(string Id, int Start, int End);
record Batch(Slot[]? Jobs);
static partial class Rules
{
    [GeneratedRegex(@"\A[A-Za-z0-9][A-Za-z0-9_-]{0,63}\z", RegexOptions.CultureInvariant)]
    private static partial Regex Identifier();
    internal static bool ValidWindow(int start, int end) => start >= 0 && end > start && end <= 1440;
    internal static bool ValidId(string? value) => value is not null && Identifier().IsMatch(value);
}
