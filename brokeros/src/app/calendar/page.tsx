import { createClient } from '@/lib/supabase/server'
import { Calendar, Clock, User } from 'lucide-react'
import { format, isToday, isTomorrow, isPast } from 'date-fns'
import { es } from 'date-fns/locale'

export const dynamic = 'force-dynamic'

export default async function CalendarPage() {
  let events: any[] = []

  try {
    const supabase = createClient()
    const { data } = await supabase
      .from('calendar_events')
      .select('*')
      .order('start_at', { ascending: true })
      .limit(100)
    events = data ?? []
  } catch {
    // empty state
  }

  const upcoming = events.filter((e) => !isPast(new Date(e.start_at)))
  const past = events.filter((e) => isPast(new Date(e.start_at)))

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <Calendar className="h-6 w-6 text-blue-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Calendario</h1>
          <p className="text-gray-400 text-sm">{upcoming.length} próximos · {past.length} pasados</p>
        </div>
      </div>

      {events.length === 0 ? (
        <div className="bg-gray-900 rounded-xl border border-gray-800 p-10 text-center">
          <Calendar className="h-10 w-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No hay eventos registrados.</p>
        </div>
      ) : (
        <>
          {upcoming.length > 0 && (
            <section className="space-y-2">
              <h2 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Próximos</h2>
              {upcoming.map((ev) => (
                <EventCard key={ev.id} event={ev} />
              ))}
            </section>
          )}

          {past.length > 0 && (
            <section className="space-y-2">
              <h2 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Pasados</h2>
              {past.slice(0, 10).map((ev) => (
                <EventCard key={ev.id} event={ev} faded />
              ))}
            </section>
          )}
        </>
      )}
    </div>
  )
}

function EventCard({ event, faded = false }: { event: any; faded?: boolean }) {
  const startDate = new Date(event.start_at)
  const todayEvent = isToday(startDate)
  const tomorrowEvent = isTomorrow(startDate)

  const dateLabel = todayEvent
    ? 'Hoy'
    : tomorrowEvent
    ? 'Mañana'
    : format(startDate, "d MMM yyyy", { locale: es })

  return (
    <div className={`bg-gray-900 rounded-xl border p-4 flex items-start gap-4 transition-colors ${
      todayEvent ? 'border-blue-700' : 'border-gray-800 hover:border-gray-700'
    } ${faded ? 'opacity-50' : ''}`}>
      <div className={`flex-shrink-0 text-center px-3 py-2 rounded-lg ${todayEvent ? 'bg-blue-900' : 'bg-gray-800'}`}>
        <p className={`text-xs font-medium ${todayEvent ? 'text-blue-300' : 'text-gray-400'}`}>{dateLabel}</p>
        <p className={`text-sm font-mono font-bold ${todayEvent ? 'text-blue-200' : 'text-gray-300'}`}>
          {format(startDate, 'HH:mm')}
        </p>
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <p className="text-sm font-semibold text-white">{event.title}</p>
          {event.event_type && (
            <span className="text-xs px-2 py-0.5 rounded-full bg-gray-800 text-gray-400 flex-shrink-0">
              {event.event_type}
            </span>
          )}
        </div>
        {event.description && (
          <p className="text-xs text-gray-500 mt-1 line-clamp-2">{event.description}</p>
        )}
        {event.contact_name && (
          <p className="text-xs text-gray-600 flex items-center gap-1 mt-1">
            <User className="h-3 w-3" />
            {event.contact_name}
          </p>
        )}
      </div>
    </div>
  )
}
