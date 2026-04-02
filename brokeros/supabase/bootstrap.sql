-- BrokerOS Bootstrap SQL
-- Idempotent: safe to run multiple times
-- Run this in the Supabase SQL Editor

-- ============================================================
-- TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS organizations (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT NOT NULL,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users_profile (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id      UUID REFERENCES organizations(id) ON DELETE CASCADE,
  full_name   TEXT,
  role        TEXT,
  email       TEXT,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_profiles (
  id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id                   UUID REFERENCES organizations(id) ON DELETE CASCADE,
  user_id                  UUID,
  name                     TEXT NOT NULL,
  is_active                BOOLEAN NOT NULL DEFAULT false,
  min_ticket_usd           NUMERIC,
  preferred_neighborhoods  JSONB DEFAULT '[]'::jsonb,
  focus_property_types     JSONB DEFAULT '[]'::jsonb,
  notes                    TEXT,
  created_at               TIMESTAMPTZ DEFAULT NOW(),
  updated_at               TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS alliances (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id          UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name            TEXT NOT NULL,
  type            TEXT,
  contact_name    TEXT,
  contact_email   TEXT,
  contact_phone   TEXT,
  neighborhoods   JSONB DEFAULT '[]'::jsonb,
  min_ticket_usd  NUMERIC,
  score           INTEGER,
  pros            JSONB DEFAULT '[]'::jsonb,
  cons            JSONB DEFAULT '[]'::jsonb,
  status          TEXT DEFAULT 'prospect',
  notes           TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS buyers (
  id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id                   UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name                     TEXT NOT NULL,
  email                    TEXT,
  phone                    TEXT,
  min_budget_usd           NUMERIC,
  max_budget_usd           NUMERIC,
  preferred_neighborhoods  JSONB DEFAULT '[]'::jsonb,
  property_types           JSONB DEFAULT '[]'::jsonb,
  score                    INTEGER,
  status                   TEXT DEFAULT 'active',
  notes                    TEXT,
  created_at               TIMESTAMPTZ DEFAULT NOW(),
  updated_at               TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS owners (
  id                     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id                 UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name                   TEXT NOT NULL,
  email                  TEXT,
  phone                  TEXT,
  property_address       TEXT,
  property_neighborhood  TEXT,
  property_price_usd     NUMERIC,
  score                  INTEGER,
  status                 TEXT DEFAULT 'active',
  notes                  TEXT,
  created_at             TIMESTAMPTZ DEFAULT NOW(),
  updated_at             TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS intelligence_items (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id      UUID REFERENCES organizations(id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  content     TEXT,
  source      TEXT,
  category    TEXT,
  tags        JSONB DEFAULT '[]'::jsonb,
  created_at  TIMESTAMPTZ DEFAULT NOW(),
  updated_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS messages (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  contact_name  TEXT,
  contact_type  TEXT,
  direction     TEXT NOT NULL CHECK (direction IN ('in', 'out')),
  content       TEXT,
  channel       TEXT,
  read_at       TIMESTAMPTZ,
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS calendar_events (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  title         TEXT NOT NULL,
  description   TEXT,
  start_at      TIMESTAMPTZ NOT NULL,
  end_at        TIMESTAMPTZ,
  event_type    TEXT,
  contact_name  TEXT,
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS metrics (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  metric_name   TEXT NOT NULL,
  metric_value  NUMERIC NOT NULL,
  metric_date   DATE NOT NULL,
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS intake_leads (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id            UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name              TEXT NOT NULL,
  email             TEXT,
  phone             TEXT,
  source            TEXT,
  property_interest TEXT,
  budget_usd        NUMERIC,
  neighborhood      TEXT,
  status            TEXT DEFAULT 'new',
  notes             TEXT,
  created_at        TIMESTAMPTZ DEFAULT NOW(),
  updated_at        TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- ROW LEVEL SECURITY
-- ============================================================

ALTER TABLE organizations     ENABLE ROW LEVEL SECURITY;
ALTER TABLE users_profile     ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_profiles    ENABLE ROW LEVEL SECURITY;
ALTER TABLE alliances         ENABLE ROW LEVEL SECURITY;
ALTER TABLE buyers            ENABLE ROW LEVEL SECURITY;
ALTER TABLE owners            ENABLE ROW LEVEL SECURITY;
ALTER TABLE intelligence_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages          ENABLE ROW LEVEL SECURITY;
ALTER TABLE calendar_events   ENABLE ROW LEVEL SECURITY;
ALTER TABLE metrics           ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_leads      ENABLE ROW LEVEL SECURITY;

-- ============================================================
-- RLS POLICIES (DROP + CREATE for idempotency)
-- ============================================================

-- organizations
DROP POLICY IF EXISTS "org_isolation_select" ON organizations;
DROP POLICY IF EXISTS "org_isolation_insert" ON organizations;
DROP POLICY IF EXISTS "org_isolation_update" ON organizations;
DROP POLICY IF EXISTS "org_isolation_delete" ON organizations;
CREATE POLICY "org_isolation_select" ON organizations FOR SELECT USING (true);
CREATE POLICY "org_isolation_insert" ON organizations FOR INSERT WITH CHECK (true);
CREATE POLICY "org_isolation_update" ON organizations FOR UPDATE USING (true);
CREATE POLICY "org_isolation_delete" ON organizations FOR DELETE USING (true);

-- users_profile
DROP POLICY IF EXISTS "org_isolation_select" ON users_profile;
DROP POLICY IF EXISTS "org_isolation_insert" ON users_profile;
DROP POLICY IF EXISTS "org_isolation_update" ON users_profile;
DROP POLICY IF EXISTS "org_isolation_delete" ON users_profile;
CREATE POLICY "org_isolation_select" ON users_profile FOR SELECT USING (org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON users_profile FOR INSERT WITH CHECK (org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON users_profile FOR UPDATE USING (org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON users_profile FOR DELETE USING (org_id::text = current_setting('app.org_id', true));

-- agent_profiles
DROP POLICY IF EXISTS "org_isolation_select" ON agent_profiles;
DROP POLICY IF EXISTS "org_isolation_insert" ON agent_profiles;
DROP POLICY IF EXISTS "org_isolation_update" ON agent_profiles;
DROP POLICY IF EXISTS "org_isolation_delete" ON agent_profiles;
CREATE POLICY "org_isolation_select" ON agent_profiles FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON agent_profiles FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON agent_profiles FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON agent_profiles FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- alliances
DROP POLICY IF EXISTS "org_isolation_select" ON alliances;
DROP POLICY IF EXISTS "org_isolation_insert" ON alliances;
DROP POLICY IF EXISTS "org_isolation_update" ON alliances;
DROP POLICY IF EXISTS "org_isolation_delete" ON alliances;
CREATE POLICY "org_isolation_select" ON alliances FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON alliances FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON alliances FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON alliances FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- buyers
DROP POLICY IF EXISTS "org_isolation_select" ON buyers;
DROP POLICY IF EXISTS "org_isolation_insert" ON buyers;
DROP POLICY IF EXISTS "org_isolation_update" ON buyers;
DROP POLICY IF EXISTS "org_isolation_delete" ON buyers;
CREATE POLICY "org_isolation_select" ON buyers FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON buyers FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON buyers FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON buyers FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- owners
DROP POLICY IF EXISTS "org_isolation_select" ON owners;
DROP POLICY IF EXISTS "org_isolation_insert" ON owners;
DROP POLICY IF EXISTS "org_isolation_update" ON owners;
DROP POLICY IF EXISTS "org_isolation_delete" ON owners;
CREATE POLICY "org_isolation_select" ON owners FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON owners FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON owners FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON owners FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- intelligence_items
DROP POLICY IF EXISTS "org_isolation_select" ON intelligence_items;
DROP POLICY IF EXISTS "org_isolation_insert" ON intelligence_items;
DROP POLICY IF EXISTS "org_isolation_update" ON intelligence_items;
DROP POLICY IF EXISTS "org_isolation_delete" ON intelligence_items;
CREATE POLICY "org_isolation_select" ON intelligence_items FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON intelligence_items FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON intelligence_items FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON intelligence_items FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- messages
DROP POLICY IF EXISTS "org_isolation_select" ON messages;
DROP POLICY IF EXISTS "org_isolation_insert" ON messages;
DROP POLICY IF EXISTS "org_isolation_update" ON messages;
DROP POLICY IF EXISTS "org_isolation_delete" ON messages;
CREATE POLICY "org_isolation_select" ON messages FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON messages FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON messages FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON messages FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- calendar_events
DROP POLICY IF EXISTS "org_isolation_select" ON calendar_events;
DROP POLICY IF EXISTS "org_isolation_insert" ON calendar_events;
DROP POLICY IF EXISTS "org_isolation_update" ON calendar_events;
DROP POLICY IF EXISTS "org_isolation_delete" ON calendar_events;
CREATE POLICY "org_isolation_select" ON calendar_events FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON calendar_events FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON calendar_events FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON calendar_events FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- metrics
DROP POLICY IF EXISTS "org_isolation_select" ON metrics;
DROP POLICY IF EXISTS "org_isolation_insert" ON metrics;
DROP POLICY IF EXISTS "org_isolation_update" ON metrics;
DROP POLICY IF EXISTS "org_isolation_delete" ON metrics;
CREATE POLICY "org_isolation_select" ON metrics FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON metrics FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON metrics FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON metrics FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- intake_leads
DROP POLICY IF EXISTS "org_isolation_select" ON intake_leads;
DROP POLICY IF EXISTS "org_isolation_insert" ON intake_leads;
DROP POLICY IF EXISTS "org_isolation_update" ON intake_leads;
DROP POLICY IF EXISTS "org_isolation_delete" ON intake_leads;
CREATE POLICY "org_isolation_select" ON intake_leads FOR SELECT USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_insert" ON intake_leads FOR INSERT WITH CHECK (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_update" ON intake_leads FOR UPDATE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));
CREATE POLICY "org_isolation_delete" ON intake_leads FOR DELETE USING (org_id IS NULL OR org_id::text = current_setting('app.org_id', true));

-- ============================================================
-- SEED: Default organization
-- ============================================================

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM organizations LIMIT 1) THEN
    INSERT INTO organizations (id, name) VALUES (gen_random_uuid(), 'Mi Organización');
  END IF;
END $$;
