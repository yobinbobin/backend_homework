CREATE TABLE IF NOT EXISTS bays (id text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS requests (
  bay text NOT NULL REFERENCES bays(id),
  token text NOT NULL,
  fingerprint text NOT NULL,
  PRIMARY KEY (bay, token)
);
CREATE TABLE IF NOT EXISTS bookings (
  bay text NOT NULL,
  token text NOT NULL,
  job_id text NOT NULL,
  start_min integer NOT NULL CHECK (start_min >= 0),
  end_min integer NOT NULL CHECK (end_min > start_min AND end_min <= 1440),
  PRIMARY KEY (bay, job_id),
  FOREIGN KEY (bay, token) REFERENCES requests(bay, token)
);
-- Non-destructive v1 -> v2 migration. Fresh rows and recreated IDs receive fresh ETags.
ALTER TABLE bookings ADD COLUMN IF NOT EXISTS version uuid NOT NULL DEFAULT gen_random_uuid();
CREATE INDEX IF NOT EXISTS bookings_by_start ON bookings(bay, start_min, end_min);
