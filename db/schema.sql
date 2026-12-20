  CREATE TABLE IF NOT EXISTS outreach_events (
     id          BIGSERIAL PRIMARY KEY,
     lead_id     TEXT         NOT NULL,
     stage       SMALLINT     NOT NULL CHECK (stage >= 0),
     email       TEXT         NOT NULL,
     state       TEXT         NOT NULL DEFAULT 'CLAIMED',
                              -- CLAIMED, DRAFT_READY, SENT, REPLIED
     draft_id    TEXT,
     thread_id   TEXT,
     message_id TEXT,
     created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
     sent_at     TIMESTAMPTZ,
     UNIQUE (lead_id, stage)
  );

  CREATE TABLE IF NOT EXISTS suppression (
     email      TEXT PRIMARY KEY,
     reason     TEXT NOT NULL,
     created_at TIMESTAMPTZ NOT NULL DEFAULT now()
  );

  CREATE TABLE IF NOT EXISTS found_places (     -- Workflow 0
     place_id   TEXT PRIMARY KEY,                -- Google's ID: never look twice
     company    TEXT,
     website    TEXT,
     lead_id    TEXT,
     email      TEXT,
     note       TEXT,
     found_at   TIMESTAMPTZ NOT NULL DEFAULT now()
  );



