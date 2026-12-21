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



-- Production A and D must all call this function with the same cap and zone.
-- Use a fresh statement snapshot AFTER waiting for concurrent claimers.
CREATE OR REPLACE FUNCTION public.outreach_claim(
    p_lead text, p_stage integer, p_email text, p_cap integer, p_zone text
) RETURNS TABLE (lead_id text, stage smallint)
LANGUAGE plpgsql VOLATILE SECURITY INVOKER
SET search_path = pg_catalog, public AS $claim$
DECLARE
    at_time timestamptz;
    local_day date;
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Outreach claims require READ COMMITTED';
    END IF;
    IF p_cap IS NULL OR p_cap <= 0 OR nullif(trim(p_zone),'') IS NULL THEN
        RETURN;
    END IF;
    PERFORM pg_advisory_xact_lock(728145, 9162);
    at_time := clock_timestamp();
    local_day := (at_time AT TIME ZONE p_zone)::date;
    IF (SELECT count(*) FROM public.outreach_events e
        WHERE e.created_at >= (local_day::timestamp AT TIME ZONE p_zone)
          AND e.created_at < ((local_day + 1)::timestamp AT TIME ZONE p_zone)) >= p_cap THEN
        RETURN;
    END IF;
    RETURN QUERY
        INSERT INTO public.outreach_events AS e (lead_id,stage,email,created_at)
        SELECT p_lead,p_stage::smallint,lower(trim(p_email)),at_time
        WHERE NOT EXISTS (SELECT 1 FROM public.suppression s WHERE lower(s.email) IN (lower(trim(p_email)), '@'||split_part(lower(trim(p_email)),'@',2)))
        ON CONFLICT DO NOTHING RETURNING e.lead_id,e.stage;
END;
$claim$;
