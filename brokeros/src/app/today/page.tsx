import { createClient } from '@/lib/supabase/server'
import { format } from 'date-fns'
import { es } from 'date-fns/locale'
import { Clock, Calendar, MessageSquare, TrendingUp, UserPlus } from 'lucide-react'

export const dynamic = 'force-dynamic'

export default async function TodayPage() {
  const today = new Date()
  const todayStr = format(today, "EEEE d 'de' MMMM yyyy", { locale: es })

  let events: any[] = []
  let recentMessages: any[] = []
  let recentLeads: any[] = []
  let metrics: any[] = []

  try {
    const supabase = createClient()
    const startOfDay = new Date(today)
    startOfDay.setHours(0, 0, 0, 0)
    const endOfDay = new Date(today)
    endOfDay.setHours(23, 59, 59, 999)

    const [eventsRes, messagesRes, leadsRes, metricsRes] = await Promise.all([
      supabase
        .from('calendar_events')
        .select('*')
        .gte('start_at', startOfDay.toISOString())
        .lte('start_at', endOfDay.toISOString())
        .order('start_at', { ascending: true })
        .limit(5),
      supabase
        .from('messages')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(5),
      supabase
        .from('intake_leads')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(5),
      supabase
        .from('metrics')
        .select('*')
        .order('metric_date', { ascending: false })
        .limit(6),
    ])

    events = eventsRes.data ?? []
    recentMessages = messagesRes.data ?? []
    recentLeads = leadsRes.data ?? []
    metrics = metricsRes.data ?? []
  } catch {
    // Show empty state if Supabase not configured
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <Clock className="h-6 w-6 text-blue-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Panel de hoy</h1>
          <p className="text-gray-400 text-sm capitalize">{todayStr}</p>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard label="Eventos hoy" value={events.length} icon={<Calendar className="h-5 w-5 text-blue-400" />} />
        <StatCard label="Mensajes recientes" value={recentMessages.length} icon={<MessageSquare className="h-5 w-5 text-green-400" />} />
        <StatCard label="Leads nuevos" value={recentLeads.length} icon={<UserPlus className="h-5 w-5 text-yellow-400" />} />
        <StatCard label="Métricas registradas" value={metrics.length} icon={<TrendingUp className="h-5 w-5 text-purple-400" />} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Today's events */}
        <section className="bg-gray-900 rounded-xl border border-gray-800 p-5">
          <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-4 flex items-center gap-2">
            <Calendar className="h-4 w-4 text-blue-400" />
            Eventos de hoy
          </h2>
          {events.length === 0 ? (
            <p className="text-gray-600 text-sm">Sin eventos para hoy.</p>
          ) : (
            <ul className="space-y-3">
              {events.map((ev) => (
                <li key={ev.id} className="flex items-start gap-3">
                  <span className="text-xs text-blue-400 font-mono mt-0.5 whitespace-nowrap">
                    {format(new Date(ev.start_at), 'HH:mm')}
                  </span>
                  <div>
                    <p className="text-sm text-gray-100 font-medium">{ev.title}</p>
                    {ev.contact_name && (
                      <p className="text-xs text-gray-500">{ev.contact_name}</p>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Recent messages */}
        <section className="bg-gray-900 rounded-xl border border-gray-800 p-5">
          <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-4 flex items-center gap-2">
            <MessageSquare className="h-4 w-4 text-green-400" />
            Mensajes recientes
          </h2>
          {recentMessages.length === 0 ? (
            <p className="text-gray-600 text-sm">Sin mensajes recientes.</p>
          ) : (
            <ul className="space-y-3">
              {recentMessages.map((msg) => (
                <li key={msg.id} className="flex items-start gap-3">
                  <span className={`text-xs font-bold px-1.5 py-0.5 rounded mt-0.5 ${msg.direction === 'in' ? 'bg-green-900 text-green-300' : 'bg-blue-900 text-blue-300'}`}>
                    {msg.direction === 'in' ? 'IN' : 'OUT'}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm text-gray-100 font-medium">{msg.contact_name ?? 'Desconocido'}</p>
                    <p className="text-xs text-gray-500 truncate">{msg.content ?? '—'}</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Recent leads */}
        <section className="bg-gray-900 rounded-xl border border-gray-800 p-5">
          <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-4 flex items-center gap-2">
            <UserPlus className="h-4 w-4 text-yellow-400" />
            Leads recientes
          </h2>
          {recentLeads.length === 0 ? (
            <p className="text-gray-600 text-sm">Sin leads registrados.</p>
          ) : (
            <ul className="space-y-3">
              {recentLeads.map((lead) => (
                <li key={lead.id} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-100 font-medium">{lead.name}</p>
                    <p className="text-xs text-gray-500">{lead.source ?? 'Sin fuente'} · {lead.neighborhood ?? 'Sin barrio'}</p>
                  </div>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${statusColor(lead.status)}`}>
                    {lead.status}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Key metrics */}
        <section className="bg-gray-900 rounded-xl border border-gray-800 p-5">
          <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-4 flex items-center gap-2">
            <TrendingUp className="h-4 w-4 text-purple-400" />
            Métricas recientes
          </h2>
          {metrics.length === 0 ? (
            <p className="text-gray-600 text-sm">Sin métricas registradas.</p>
          ) : (
            <ul className="space-y-3">
              {metrics.map((m) => (
                <li key={m.id} className="flex items-center justify-between">
                  <span className="text-sm text-gray-300">{m.metric_name}</span>
                  <div className="text-right">
                    <span className="text-sm font-bold text-white">{m.metric_value}</span>
                    <p className="text-xs text-gray-600">{format(new Date(m.metric_date), 'dd/MM/yy')}</p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  )
}

function StatCard({ label, value, icon }: { label: string; value: number; icon: React.ReactNode }) {
  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4 flex items-center gap-3">
      {icon}
      <div>
        <p className="text-2xl font-bold text-white">{value}</p>
        <p className="text-xs text-gray-500">{label}</p>
      </div>
    </div>
  )
}

function statusColor(status: string) {
  switch (status) {
    case 'new': return 'bg-blue-900 text-blue-300'
    case 'contacted': return 'bg-yellow-900 text-yellow-300'
    case 'qualified': return 'bg-green-900 text-green-300'
    case 'lost': return 'bg-red-900 text-red-300'
    default: return 'bg-gray-800 text-gray-400'
  }
}
