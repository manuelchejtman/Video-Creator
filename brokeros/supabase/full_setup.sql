-- =================================================================
-- BrokerOS Full Setup SQL — Versión documentada
-- =================================================================
-- Este archivo es idéntico a bootstrap.sql pero con comentarios
-- detallados para facilitar la comprensión y el mantenimiento.
-- Es idempotente: se puede ejecutar múltiples veces sin errores.
-- Ejecutar en: Supabase Dashboard > SQL Editor
-- =================================================================

-- -----------------------------------------------------------------
-- SECCIÓN 1: TABLAS
-- Usamos CREATE TABLE IF NOT EXISTS para idempotencia.
-- Todas las tablas tienen:
--   - id UUID como clave primaria con gen_random_uuid()
--   - org_id para aislamiento multi-tenant (puede ser NULL en dev)
--   - created_at con timestamp automático
-- -----------------------------------------------------------------

-- Tabla raíz del tenant: una fila por organización (broker)
CREATE TABLE IF NOT EXISTS organizations (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT NOT NULL,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Perfiles de usuario internos (administradores, agentes)
CREATE TABLE IF NOT EXISTS users_profile (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id      UUID REFERENCES organizations(id) ON DELETE CASCADE,
  full_name   TEXT,
  role        TEXT,           -- ej: 'admin', 'agent'
  email       TEXT,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Perfiles de agente / ICP (Ideal Customer Profile)
-- is_active = true indica el perfil ICP actualmente en uso para scoring
CREATE TABLE IF NOT EXISTS agent_profiles (
  id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id                   UUID REFERENCES organizations(id) ON DELETE CASCADE,
  user_id                  UUID,           -- referencia opcional a auth.users
  name                     TEXT NOT NULL,
  is_active                BOOLEAN NOT NULL DEFAULT false,
  min_ticket_usd           NUMERIC,        -- ticket mínimo en USD
  preferred_neighborhoods  JSONB DEFAULT '[]'::jsonb,  -- array de strings
  focus_property_types     JSONB DEFAULT '[]'::jsonb,  -- array de strings
  notes                    TEXT,
  created_at               TIMESTAMPTZ DEFAULT NOW(),
  updated_at               TIMESTAMPTZ DEFAULT NOW()
);

-- Alianzas con otros brokers, desarrolladoras, etc.
CREATE TABLE IF NOT EXISTS alliances (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id          UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name            TEXT NOT NULL,
  type            TEXT,           -- ej: 'broker', 'desarrolladora', 'gestor'
  contact_name    TEXT,
  contact_email   TEXT,
  contact_phone   TEXT,
  neighborhoods   JSONB DEFAULT '[]'::jsonb,  -- barrios donde opera
  min_ticket_usd  NUMERIC,
  score           INTEGER,        -- score calculado vs ICP activo (0-100)
  pros            JSONB DEFAULT '[]'::jsonb,  -- ventajas (array de strings)
  cons            JSONB DEFAULT '[]'::jsonb,  -- desventajas (array de strings)
  status          TEXT DEFAULT 'prospect',    -- 'prospect', 'active', 'inactive'
  notes           TEXT,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Compradores potenciales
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
  status                   TEXT DEFAULT 'active',  -- 'active', 'warm', 'cold', 'lost'
  notes                    TEXT,
  created_at               TIMESTAMPTZ DEFAULT NOW(),
  updated_at               TIMESTAMPTZ DEFAULT NOW()
);

-- Propietarios con propiedades disponibles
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
  status                 TEXT DEFAULT 'active',  -- 'active', 'listed', 'sold'
  notes                  TEXT,
  created_at             TIMESTAMPTZ DEFAULT NOW(),
  updated_at             TIMESTAMPTZ DEFAULT NOW()
);

-- Items de inteligencia de mercado (noticias, tendencias, datos)
CREATE TABLE IF NOT EXISTS intelligence_items (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id      UUID REFERENCES organizations(id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  content     TEXT,
  source      TEXT,           -- ej: 'ZonaProp', 'Infobae', 'interno'
  category    TEXT,           -- ej: 'precios', 'demanda', 'regulación'
  tags        JSONB DEFAULT '[]'::jsonb,
  created_at  TIMESTAMPTZ DEFAULT NOW(),
  updated_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Mensajes con contactos (buyers, owners, alianzas)
CREATE TABLE IF NOT EXISTS messages (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  contact_name  TEXT,
  contact_type  TEXT,           -- 'buyer', 'owner', 'alliance', 'lead'
  direction     TEXT NOT NULL CHECK (direction IN ('in', 'out')),
  content       TEXT,
  channel       TEXT,           -- 'whatsapp', 'email', 'instagram', etc.
  read_at       TIMESTAMPTZ,    -- NULL si no fue leído
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Eventos de calendario (reuniones, visitas, llamadas)
CREATE TABLE IF NOT EXISTS calendar_events (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  title         TEXT NOT NULL,
  description   TEXT,
  start_at      TIMESTAMPTZ NOT NULL,
  end_at        TIMESTAMPTZ,
  event_type    TEXT,           -- 'visita', 'llamada', 'reunión', 'otro'
  contact_name  TEXT,
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Métricas del negocio (KPIs, indicadores)
CREATE TABLE IF NOT EXISTS metrics (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
  metric_name   TEXT NOT NULL,   -- ej: 'leads_mes', 'conversion_rate', 'operaciones'
  metric_value  NUMERIC NOT NULL,
  metric_date   DATE NOT NULL,
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Leads de intake (primero contacto antes de calificar)
CREATE TABLE IF NOT EXISTS intake_leads (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id            UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name              TEXT NOT NULL,
  email             TEXT,
  phone             TEXT,
  source            TEXT,             -- 'referido', 'portal', 'instagram', etc.
  property_interest TEXT,             -- descripción libre del interés
  budget_usd        NUMERIC,
  neighborhood      TEXT,
  status            TEXT DEFAULT 'new',  -- 'new', 'contacted', 'qualified', 'lost'
  notes             TEXT,
  created_at        TIMESTAMPTZ DEFAULT NOW(),
  updated_at        TIMESTAMPTZ DEFAULT NOW()
);

-- -----------------------------------------------------------------
-- SECCIÓN 2: ROW LEVEL SECURITY (RLS)
-- Habilitamos RLS en todas las tablas para aislamiento de datos.
-- Las políticas filtran por org_id usando current_setting('app.org_id').
-- En desarrollo sin multi-tenancy activo, las políticas permiten
-- acceso cuando org_id IS NULL o no se configuró el setting.
-- -----------------------------------------------------------------

ALTER TABLE organizations      ENABLE ROW LEVEL SECURITY;
ALTER TABLE users_profile      ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_profiles     ENABLE ROW LEVEL SECURITY;
ALTER TABLE alliances          ENABLE ROW LEVEL SECURITY;
ALTER TABLE buyers             ENABLE ROW LEVEL SECURITY;
ALTER TABLE owners             ENABLE ROW LEVEL SECURITY;
ALTER TABLE intelligence_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages           ENABLE ROW LEVEL SECURITY;
ALTER TABLE calendar_events    ENABLE ROW LEVEL SECURITY;
ALTER TABLE metrics            ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_leads       ENABLE ROW LEVEL SECURITY;

-- -----------------------------------------------------------------
-- SECCIÓN 3: POLÍTICAS RLS
-- Patrón: DROP IF EXISTS + CREATE (no existe CREATE POLICY IF NOT EXISTS)
-- Cada tabla tiene 4 políticas: SELECT, INSERT, UPDATE, DELETE
-- -----------------------------------------------------------------

-- organizations (acceso abierto para poder bootstrapear)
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

-- agent_profiles (permisivo en dev: acepta org_id NULL)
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

-- -----------------------------------------------------------------
-- SECCIÓN 4: SEED INICIAL
-- Insertamos una organización default solo si la tabla está vacía.
-- Usamos DO $$ ... $$ para lógica condicional idempotente.
-- -----------------------------------------------------------------

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM organizations LIMIT 1) THEN
    INSERT INTO organizations (id, name) VALUES (gen_random_uuid(), 'Mi Organización');
    RAISE NOTICE 'Organización default creada.';
  ELSE
    RAISE NOTICE 'Ya existe una organización, no se insertó seed.';
  END IF;
END $$;

-- -----------------------------------------------------------------
-- SECCIÓN 5: DATOS DE EJEMPLO (opcional, comentado)
-- Descomentá para poblar la base con datos de prueba.
-- -----------------------------------------------------------------

/*
-- Ejemplo de perfil ICP
INSERT INTO agent_profiles (name, is_active, min_ticket_usd, preferred_neighborhoods, focus_property_types, notes)
VALUES (
  'ICP Premium 2024',
  true,
  300000,
  '["Palermo", "Recoleta", "Belgrano", "Núñez"]'::jsonb,
  '["departamento", "PH", "casa"]'::jsonb,
  'Perfil para el segmento premium de CABA'
);

-- Ejemplo de alianza
INSERT INTO alliances (name, type, contact_name, contact_email, neighborhoods, min_ticket_usd, status, pros, cons)
VALUES (
  'Inmobiliaria Ejemplo',
  'broker',
  'María García',
  'maria@ejemplo.com',
  '["Palermo", "Villa Crespo"]'::jsonb,
  250000,
  'active',
  '["Buena cartera de propiedades", "Equipo profesional"]'::jsonb,
  '["Comisión alta"]'::jsonb
);

-- Ejemplo de evento de calendario
INSERT INTO calendar_events (title, description, start_at, event_type, contact_name)
VALUES (
  'Reunión con cliente',
  'Presentación de propiedades en Palermo',
  NOW() + INTERVAL '1 day',
  'reunión',
  'Carlos López'
);

-- Ejemplo de métrica
INSERT INTO metrics (metric_name, metric_value, metric_date)
VALUES
  ('leads_mes', 12, CURRENT_DATE),
  ('visitas_mes', 8, CURRENT_DATE),
  ('conversion_rate', 25, CURRENT_DATE);
*/
