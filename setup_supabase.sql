CREATE TABLE IF NOT EXISTS team_registrations (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reg_type TEXT NOT NULL DEFAULT 'individual',
  school_name TEXT NOT NULL DEFAULT '',
  school_email TEXT NOT NULL DEFAULT '',
  school_phone TEXT NOT NULL DEFAULT '',
  teams_json JSONB NOT NULL,
  team_count INTEGER NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
