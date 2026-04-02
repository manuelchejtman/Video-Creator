# BrokerOS — Setup y Pruebas

## 1. Requisitos

- Node.js 18+
- Cuenta en [Supabase](https://supabase.com) (plan free sirve)
- Git

---

## 2. Setup local

```bash
# 1. Clonar el repo
git clone <url-del-repo>
cd brokeros

# 2. Instalar dependencias
npm install

# 3. Crear el archivo de variables de entorno
cp .env.example .env.local
# Editar .env.local con tus credenciales de Supabase
```

### Variables en `.env.local`

```env
NEXT_PUBLIC_SUPABASE_URL=https://xxxxxxxxxxxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIs...
```

Se consiguen en: Supabase → tu proyecto → Settings → API

---

## 3. Setup de base de datos

### Opción A: bootstrap.sql (recomendada)

1. Ir a Supabase → SQL Editor
2. Pegar el contenido de `supabase/bootstrap.sql`
3. Ejecutar

**Es idempotente** — se puede ejecutar N veces sin errores y sin borrar datos.

### Opción B: full_setup.sql (documentada)

Mismo que bootstrap pero con comentarios explicando cada sección. Usar si querés entender qué hace cada bloque.

### Error común: `CREATE POLICY IF NOT EXISTS`

Supabase (Postgres 14) **NO soporta** esta sintaxis. Los SQL usan `DROP POLICY IF EXISTS` + `CREATE POLICY` para evitar este error.

---

## 4. Correr el proyecto

```bash
npm run dev
# Abre http://localhost:3000
```

---

## 5. Checklist de pruebas

### Setup mínimo

- [ ] `npm run dev` corre sin errores en consola
- [ ] `http://localhost:3000` redirige o muestra alguna página

### Rutas accesibles (deben cargar sin error 500)

- [ ] `/today` — Panel de hoy (puede mostrar estado vacío)
- [ ] `/alliances` — Lista de alianzas
- [ ] `/intelligence` — Inteligencia de mercado
- [ ] `/intake` — Intake de leads + Panel ICP
- [ ] `/messages` — Mensajes
- [ ] `/calendar` — Calendario
- [ ] `/metrics` — Métricas

### ICP activo

1. Ir a `/intake`
2. En el panel **"Perfil ICP activo"** → hacer click en **"Crear nuevo perfil ICP"**
3. Completar: nombre, ticket mínimo (ej: 350000), barrios (ej: Palermo, Recoleta)
4. Guardar → el perfil aparece en la lista
5. Hacer click en **"Activar como ICP"**
6. Verificar que aparece el banner azul con el ICP activo

### Recalcular scores de alianzas

1. Tener al menos una alianza en la tabla `alliances`
2. Ir a `/alliances`
3. Hacer click en **"Recalcular scores"**
4. Los scores se actualizan según el ICP activo

---

## 6. Scoring — cómo funciona

### Alliance score (0–100)

| Criterio | Puntos |
|----------|--------|
| `min_ticket_usd` ≥ ICP ticket | 40 |
| `min_ticket_usd` ≥ ICP ticket × 0.7 | 20 |
| Overlap de barrios con ICP | 0–40 |
| Status `active` | 20 |
| Status `prospect` | 10 |

### Buyer score (0–100)

| Criterio | Puntos |
|----------|--------|
| `max_budget_usd` ≥ ICP ticket | 50 |
| `max_budget_usd` ≥ ICP ticket × 0.8 | 25 |
| Barrios preferidos overlappan ICP | 30 |
| Status `active` | 20 |

### Owner score (0–100)

| Criterio | Puntos |
|----------|--------|
| `property_price_usd` ≥ ICP ticket | 50 |
| `property_price_usd` ≥ ICP ticket × 0.8 | 25 |
| `property_neighborhood` en barrios ICP | 30 |
| Status `active` | 20 |

**Fallback sin ICP activo:** `min_ticket_usd = 300.000 USD`

---

## 7. Agregar datos de prueba

```sql
-- Alianza de ejemplo
INSERT INTO alliances (org_id, name, type, status, min_ticket_usd, neighborhoods, score)
SELECT id, 'Inmobiliaria XYZ', 'broker', 'active', 400000, '["Palermo", "Belgrano"]'::jsonb, 0
FROM organizations LIMIT 1;

-- Lead de ejemplo
INSERT INTO intake_leads (org_id, name, source, budget_usd, neighborhood, status)
SELECT id, 'Juan Pérez', 'referido', 350000, 'Palermo', 'new'
FROM organizations LIMIT 1;

-- Evento de ejemplo
INSERT INTO calendar_events (org_id, title, start_at, event_type)
SELECT id, 'Visita propiedad Palermo', NOW() + INTERVAL '2 hours', 'visita'
FROM organizations LIMIT 1;
```

---

## 8. Troubleshooting

### `Supabase not configured` / datos vacíos

Normal si `.env.local` no está configurado. Las páginas muestran estado vacío sin romper.

### `policy already exists`

Significa que se usó `CREATE POLICY IF NOT EXISTS` (no soportado). Solución: usar `DROP POLICY IF EXISTS` antes del `CREATE POLICY`. Los archivos SQL de este repo ya lo hacen correctamente.

### `relation "xxx" does not exist`

La tabla no existe en Supabase. Solución: ejecutar `bootstrap.sql`.

### `invalid input syntax for type uuid`

El `app.org_id` no está seteado. Las policies en este setup usan `USING (true)` para simplicidad. En producción, reemplazar con autenticación real via `auth.uid()`.

---

## 9. Estructura del proyecto

```
brokeros/
├── src/
│   ├── app/
│   │   ├── layout.tsx         # Layout con sidebar
│   │   ├── today/             # Dashboard de hoy
│   │   ├── alliances/         # Alianzas + scoring
│   │   ├── intelligence/      # Inteligencia de mercado
│   │   ├── intake/            # Leads + ICP
│   │   ├── messages/          # Mensajes
│   │   ├── calendar/          # Calendario
│   │   └── metrics/           # KPIs
│   ├── components/
│   │   ├── Sidebar.tsx
│   │   └── ScoreBadge.tsx
│   └── lib/
│       ├── scoring.ts         # Lógica ICP-aware
│       └── supabase/          # Client, server, types
├── supabase/
│   ├── bootstrap.sql          # Setup mínimo idempotente
│   └── full_setup.sql         # Setup documentado
└── docs/
    └── SETUP.md               # Este archivo
```
