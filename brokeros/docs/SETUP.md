# BrokerOS — Guía de Setup y Checklist de Pruebas

## Prerrequisitos

- **Node.js** 18 o superior (`node --version`)
- **npm** 9 o superior (viene con Node.js 18)
- **Cuenta en Supabase** (gratuita en https://supabase.com)
- Git (opcional pero recomendado)

---

## 1. Setup local

### 1.1 Clonar o copiar el proyecto

```bash
# Si usás git
git clone <url-del-repo> brokeros
cd brokeros

# O simplemente navegá a la carpeta del proyecto
cd /ruta/al/proyecto/brokeros
```

### 1.2 Instalar dependencias

```bash
npm install
```

### 1.3 Configurar variables de entorno

Copiá el archivo de ejemplo y completá con tus credenciales de Supabase:

```bash
cp .env.example .env.local
```

Editá `.env.local`:

```env
NEXT_PUBLIC_SUPABASE_URL=https://tu-proyecto.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=tu-anon-key-publica
```

**Dónde encontrar estas credenciales:**
1. Ingresá a https://supabase.com/dashboard
2. Seleccioná tu proyecto
3. Ir a **Settings > API**
4. Copiá `Project URL` → `NEXT_PUBLIC_SUPABASE_URL`
5. Copiá `anon public` key → `NEXT_PUBLIC_SUPABASE_ANON_KEY`

### 1.4 Ejecutar en desarrollo

```bash
npm run dev
```

La app estará disponible en http://localhost:3000

---

## 2. Setup de base de datos (Supabase)

### 2.1 Ejecutar el SQL de bootstrap

1. Ingresá a tu proyecto en https://supabase.com/dashboard
2. Ir a **SQL Editor** (ícono de terminal en el sidebar)
3. Crear un nuevo query
4. Copiar y pegar el contenido de `supabase/bootstrap.sql`
5. Hacer click en **Run** (o Ctrl+Enter)

El script es **idempotente**: podés ejecutarlo múltiples veces sin errores ni duplicados.

### 2.2 Verificar las tablas

Después de ejecutar el SQL, ir a **Table Editor** y verificar que existen:

- `organizations`
- `users_profile`
- `agent_profiles`
- `alliances`
- `buyers`
- `owners`
- `intelligence_items`
- `messages`
- `calendar_events`
- `metrics`
- `intake_leads`

### 2.3 Deshabilitar RLS para desarrollo rápido (opcional)

Si querés probar sin configurar `app.org_id`, podés deshabilitar RLS temporalmente:

```sql
-- SOLO PARA DESARROLLO LOCAL
ALTER TABLE agent_profiles DISABLE ROW LEVEL SECURITY;
ALTER TABLE alliances DISABLE ROW LEVEL SECURITY;
ALTER TABLE intake_leads DISABLE ROW LEVEL SECURITY;
-- Repetir para cada tabla según necesites
```

**Importante:** No deshabilites RLS en producción.

---

## 3. Checklist de pruebas por ruta

### /today — Panel de hoy

- [ ] La página carga sin errores (muestra "Sin eventos" si la DB está vacía)
- [ ] Los 4 stat cards se muestran: Eventos, Mensajes, Leads, Métricas
- [ ] Si hay datos en Supabase, aparecen en las secciones correspondientes
- [ ] Las fechas se muestran en español (formato "jueves 2 de abril 2026")

### /alliances — Alianzas

- [ ] La página carga la lista de alianzas (o empty state si no hay datos)
- [ ] Los score badges se muestran en verde (≥70), amarillo (40-69) o rojo (<40)
- [ ] El botón "Recalcular scores" funciona y muestra feedback
- [ ] Las cards muestran nombre, tipo, contacto, barrios y ticket mínimo
- [ ] Los pros/contras se muestran cuando existen

### /intelligence — Inteligencia de mercado

- [ ] La lista de items carga correctamente
- [ ] Las categorías se muestran como filtros/badges en la parte superior
- [ ] Cada card muestra título, contenido (truncado a 3 líneas), fuente y tags
- [ ] El empty state se muestra cuando no hay datos

### /intake — Intake de leads

- [ ] El panel ICP muestra el perfil activo con sus datos
- [ ] El botón "Activar como ICP" cambia el perfil activo (test con múltiples perfiles)
- [ ] El formulario de nuevo perfil ICP permite crear perfiles con barrios y tipos
- [ ] El formulario de nuevo lead registra correctamente en la tabla `intake_leads`
- [ ] La lista de leads muestra los registros con estado coloreado
- [ ] Los campos opcionales (email, teléfono, barrio) no son obligatorios

### /messages — Mensajes

- [ ] La lista carga los mensajes ordenados por fecha (más reciente primero)
- [ ] Los mensajes entrantes (IN) muestran ícono verde, salientes (OUT) azul
- [ ] El canal se muestra como badge (whatsapp, email, etc.)
- [ ] El contenido largo se trunca a 2 líneas

### /calendar — Calendario

- [ ] Los eventos se dividen en "Próximos" y "Pasados"
- [ ] Los eventos de hoy tienen borde azul destacado
- [ ] Se muestra "Hoy" / "Mañana" para fechas próximas, o la fecha completa
- [ ] Los eventos pasados se muestran con opacidad reducida

### /metrics — Métricas

- [ ] Las métricas se agrupan por nombre
- [ ] Cada card muestra el valor más reciente y la tendencia vs. el anterior
- [ ] El historial de los últimos 5 registros se muestra en cada card
- [ ] La tendencia es verde (subida) o roja (bajada)

---

## 4. Activar ICP paso a paso

El ICP (Ideal Customer Profile) define el perfil objetivo del broker y se usa para calcular el score de alianzas, compradores y propietarios.

### 4.1 Crear un perfil ICP

1. Ir a `/intake`
2. En el panel "Perfil ICP activo", hacer click en "Crear nuevo perfil ICP"
3. Completar:
   - **Nombre**: ej. "ICP Premium CABA 2024"
   - **Ticket mínimo**: ej. 300000 (en USD)
   - **Barrios preferidos**: ej. "Palermo, Recoleta, Belgrano" (separados por coma)
   - **Tipos de propiedad**: ej. "departamento, PH" (separados por coma)
4. Hacer click en "Crear perfil"

### 4.2 Activar el perfil ICP

1. El perfil aparece en la lista de "Perfiles disponibles"
2. Hacer click en "Activar como ICP"
3. El sistema desactiva todos los demás perfiles y activa el seleccionado
4. El perfil activo se muestra con el badge "ICP activo" en azul

### 4.3 Recalcular scores de alianzas

1. Ir a `/alliances`
2. Hacer click en "Recalcular scores"
3. El sistema usa el ICP activo para recalcular el score (0-100) de cada alianza
4. Los scores se actualizan en tiempo real en las cards

**Criterios de scoring para alianzas:**
- Ticket mínimo: 40 pts (match completo), 20 pts (70% del mínimo ICP)
- Superposición de barrios: hasta 40 pts proporcional al overlap
- Estado: 20 pts (active), 10 pts (prospect)

---

## 5. Insertar datos de prueba

Para probar la app con datos reales, podés ejecutar este SQL en Supabase:

```sql
-- Perfil ICP
INSERT INTO agent_profiles (name, is_active, min_ticket_usd, preferred_neighborhoods, focus_property_types)
VALUES (
  'ICP Premium 2024', true, 300000,
  '["Palermo", "Recoleta", "Belgrano"]'::jsonb,
  '["departamento", "PH"]'::jsonb
);

-- Alianzas de prueba
INSERT INTO alliances (name, type, contact_name, neighborhoods, min_ticket_usd, status, score)
VALUES
  ('InmoGrupo SRL', 'broker', 'Ana López', '["Palermo", "Villa Crespo"]'::jsonb, 280000, 'active', 75),
  ('Desarrollos Norte', 'desarrolladora', 'Pedro García', '["Núñez", "Belgrano"]'::jsonb, 400000, 'active', 85),
  ('MiniProp', 'gestor', 'Laura Martínez', '["Flores", "Caballito"]'::jsonb, 120000, 'prospect', 30);

-- Lead de prueba
INSERT INTO intake_leads (name, email, phone, source, budget_usd, neighborhood, status)
VALUES ('Carlos Pérez', 'carlos@mail.com', '+54 9 11 1234-5678', 'referido', 250000, 'Palermo', 'new');

-- Evento de calendario
INSERT INTO calendar_events (title, start_at, event_type, contact_name)
VALUES ('Reunión con Carlos Pérez', NOW() + INTERVAL '2 hours', 'reunión', 'Carlos Pérez');

-- Métricas
INSERT INTO metrics (metric_name, metric_value, metric_date)
VALUES
  ('leads_mes', 12, CURRENT_DATE),
  ('leads_mes', 8, CURRENT_DATE - INTERVAL '1 month'),
  ('visitas_mes', 6, CURRENT_DATE),
  ('conversion_rate', 33, CURRENT_DATE);

-- Item de inteligencia
INSERT INTO intelligence_items (title, content, source, category, tags)
VALUES (
  'Sube la demanda en Palermo en Q1 2024',
  'Según ZonaProp, la demanda de departamentos en Palermo creció un 18% en el primer trimestre.',
  'ZonaProp',
  'demanda',
  '["Palermo", "departamentos", "2024"]'::jsonb
);
```

---

## 6. Troubleshooting

### Error: "relation does not exist"

**Causa:** Las tablas no fueron creadas.
**Solución:** Ejecutar `supabase/bootstrap.sql` en el SQL Editor de Supabase.

### Error: "new row violates row-level security policy"

**Causa:** RLS activo y `app.org_id` no configurado.
**Solución (desarrollo):** Las políticas incluyen `org_id IS NULL OR ...`, así que los inserts sin `org_id` deberían funcionar. Si sigue fallando, deshabilitar RLS temporalmente:
```sql
ALTER TABLE <tabla> DISABLE ROW LEVEL SECURITY;
```

### Error: "permission denied for table"

**Causa:** El cliente anon no tiene permisos.
**Solución:** Verificar que RLS esté habilitado con políticas correctas, o ir a Authentication > Policies en Supabase y verificar las políticas de cada tabla.

### Error: "CREATE POLICY IF NOT EXISTS" no funciona

**Causa:** Esta sintaxis no existe en PostgreSQL.
**Solución:** El bootstrap.sql usa el patrón correcto: `DROP POLICY IF EXISTS` + `CREATE POLICY`. Si ves este error en otro script, reemplazarlo con ese patrón.

### La app no conecta con Supabase

**Causa:** Variables de entorno no configuradas.
**Solución:**
1. Verificar que existe `.env.local` (no solo `.env.example`)
2. Verificar que las variables tienen el prefijo `NEXT_PUBLIC_`
3. Reiniciar el servidor de desarrollo (`npm run dev`)

### El ICP no se activa correctamente

**Causa:** El update de `agent_profiles` falla por RLS.
**Solución:** Verificar que las políticas de `agent_profiles` están aplicadas. Ejecutar el bootstrap.sql nuevamente.

### Los scores de alianzas muestran 0

**Causa:** No hay ICP activo o las alianzas no tienen datos de barrios/ticket.
**Solución:**
1. Activar un perfil ICP desde `/intake`
2. Asegurarse de que las alianzas tienen `min_ticket_usd` y `neighborhoods` poblados
3. Hacer click en "Recalcular scores" en `/alliances`

---

## 7. Estructura del proyecto

```
brokeros/
├── src/
│   ├── app/
│   │   ├── layout.tsx          # Layout principal con sidebar
│   │   ├── globals.css         # Tailwind directives
│   │   ├── today/page.tsx      # Dashboard del día
│   │   ├── alliances/
│   │   │   ├── page.tsx        # Lista de alianzas
│   │   │   ├── RecalcScoresButton.tsx
│   │   │   └── actions.ts      # Server action: recalcular scores
│   │   ├── intelligence/page.tsx
│   │   ├── intake/
│   │   │   ├── page.tsx        # Lista + server fetch
│   │   │   ├── IcpPanel.tsx    # Panel ICP (client component)
│   │   │   ├── IntakeLeadForm.tsx # Formulario de leads
│   │   │   └── actions.ts      # Server actions: activar ICP, crear lead
│   │   ├── messages/page.tsx
│   │   ├── calendar/page.tsx
│   │   └── metrics/page.tsx
│   ├── components/
│   │   ├── Sidebar.tsx         # Navegación lateral
│   │   └── ScoreBadge.tsx      # Badge de score coloreado
│   └── lib/
│       ├── scoring.ts          # Lógica de scoring vs ICP
│       └── supabase/
│           ├── client.ts       # Cliente browser (SSR)
│           ├── server.ts       # Cliente server (SSR)
│           └── types.ts        # TypeScript types para todas las tablas
├── supabase/
│   ├── bootstrap.sql           # Script SQL mínimo e idempotente
│   └── full_setup.sql          # Script SQL completo con comentarios
├── docs/
│   └── SETUP.md                # Este archivo
├── .env.example                # Template de variables de entorno
├── package.json
├── tailwind.config.ts
└── tsconfig.json
```
