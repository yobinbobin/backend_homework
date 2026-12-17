using System.Data;
using Npgsql;

static class BookingMutations
{
    internal static void Map(WebApplication app)
    {
        const string item = "/bays/{bay}/bookings/{job}";
        app.MapGet(item, async (string bay, string job, HttpResponse response,
            NpgsqlDataSource source, CancellationToken ct) =>
        {
            if (!Rules.ValidId(bay) || !Rules.ValidId(job)) return InvalidId();
            await using var db = await source.OpenConnectionAsync(ct);
            var current = await Find(db, null, bay, job, ct);
            if (current is null) return Results.NotFound(new { error = "booking_not_found" });
            return WithTag(response, current.Slot, current.Version);
        });
        app.MapPut(item, (string bay, string job, Replacement body, HttpContext ctx,
            NpgsqlDataSource source, CancellationToken ct) => Mutate(bay, job, body, ctx, source, ct));
        app.MapDelete(item, (string bay, string job, HttpContext ctx,
            NpgsqlDataSource source, CancellationToken ct) => Mutate(bay, job, null, ctx, source, ct));
    }

    private static async Task<IResult> Mutate(string bay, string job, Replacement? body, HttpContext ctx,
        NpgsqlDataSource source, CancellationToken ct)
    {
        if (!Rules.ValidId(bay) || !Rules.ValidId(job)) return InvalidId();
        if (body is { } next && (next.Start is null || next.End is null ||
            !Rules.ValidWindow(next.Start.Value, next.End.Value)))
            return Results.BadRequest(new { error = "invalid_window" });
        if (!ctx.Request.Headers.TryGetValue("If-Match", out var tags))
            return Results.Json(new { error = "if_match_required" }, statusCode:428);
        var tag = tags.ToString();
        // This demo requires one strong UUID ETag read from this item, not "*" or a tag list.
        if (tag.Length != 38 || tag[0] != '"' || tag[^1] != '"' ||
            !Guid.TryParseExact(tag.AsSpan(1,36), "D", out _))
            return Results.BadRequest(new { error = "invalid_if_match" });
        await using var db = await source.OpenConnectionAsync(ct);
        await using var tx = await db.BeginTransactionAsync(IsolationLevel.ReadCommitted, ct);
        // Same lock as POST. Two API processes serialize changes to the same calendar.
        if (!await BookingSql.LockBay(db, tx, bay, ct)) return Stale();
        var current = await Find(db, tx, bay, job, ct);
        if (current is null || !string.Equals(FormatTag(current.Version), tag, StringComparison.Ordinal)) return Stale();

        if (body is null)
        {
            await using var delete = BookingSql.Query(db, tx,
                "DELETE FROM bookings WHERE bay=$1 AND job_id=$2", bay, job);
            await delete.ExecuteNonQueryAsync(ct);
            await tx.CommitAsync(ct);
            return Results.NoContent();
        }
        var put = new Slot(job, body.Start!.Value, body.End!.Value);
        if (put == current.Slot)
        {
            await tx.CommitAsync(ct);
            return Results.Ok(put);
        }
        await using (var conflict = BookingSql.Query(db, tx, """
            SELECT EXISTS (SELECT 1 FROM bookings WHERE bay=$1 AND job_id <> $2
                AND start_min < $3 AND end_min > $4)
            """, bay, job, put.End, put.Start))
        {
            if ((bool)(await conflict.ExecuteScalarAsync(ct))!)
                return Results.Conflict(new { error = "occupied" });
        }
        var now = Guid.NewGuid();
        await using (var update = BookingSql.Query(db, tx, """
            UPDATE bookings SET start_min=$3,end_min=$4,version=$5 WHERE bay=$1 AND job_id=$2
            """, bay, job, put.Start, put.End, now))
            await update.ExecuteNonQueryAsync(ct);
        await tx.CommitAsync(ct);
        return Results.Ok(put);
    }

    private static async Task<VersionedSlot?> Find(NpgsqlConnection db, NpgsqlTransaction? tx,
        string bay, string job, CancellationToken ct)
    {
        await using var find = BookingSql.Query(db, tx, """
            SELECT start_min,end_min,version FROM bookings WHERE bay=$1 AND job_id=$2
            """, bay, job);
        await using var rows = await find.ExecuteReaderAsync(ct);
        return await rows.ReadAsync(ct) ? new(new(job, rows.GetInt32(0), rows.GetInt32(1)), rows.GetGuid(2)) : null;
    }

    private static IResult InvalidId() => Results.BadRequest(new { error = "invalid_bay_or_job" });
    private static IResult Stale() => Results.Json(new { error = "version_does_not_match" },statusCode:412);
    private static string FormatTag(Guid version) => $"\"{version:D}\"";
    private static IResult WithTag(HttpResponse response, Slot booking, Guid version)
    {
        response.Headers.ETag = FormatTag(version);
        return Results.Ok(booking);
    }
    private sealed record VersionedSlot(Slot Slot, Guid Version);
    private sealed record Replacement(int? Start, int? End);
}

static class BookingSql
{
    internal static NpgsqlCommand Query(NpgsqlConnection db, NpgsqlTransaction? tx, string sql,
        params object[] parameters)
    {
        var cmd = new NpgsqlCommand(sql, db, tx);
        foreach (var p in parameters) cmd.Parameters.AddWithValue(p);
        return cmd;
    }

    internal static async Task<bool> LockBay(NpgsqlConnection db, NpgsqlTransaction tx, string bay,
        CancellationToken ct)
    {
        await using var take = Query(db, tx, "SELECT id FROM bays WHERE id=$1 FOR UPDATE", bay);
        return await take.ExecuteScalarAsync(ct) is string;
    }
}
