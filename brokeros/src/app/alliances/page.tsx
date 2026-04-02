import { createClient } from '@/lib/supabase/server'
import { ScoreBadge } from '@/components/ScoreBadge'
import { Users2, Phone, Mail, MapPin } from 'lucide-react'
import RecalcScoresButton from './RecalcScoresButton'

export const dynamic = 'force-dynamic'

export default async function AlliancesPage() {
  let alliances: any[] = []

  try {
    const supabase = createClient()
    const { data } = await supabase
      .from('alliances')
      .select('*')
      .order('score', { ascending: false, nullsFirst: false })
    alliances = data ?? []
  } catch {
    // empty state
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Users2 className="h-6 w-6 text-blue-400" />
          <div>
            <h1 className="text-2xl font-bold text-white">Alianzas</h1>
            <p className="text-gray-400 text-sm">{alliances.length} alianzas registradas</p>
          </div>
        </div>
        <RecalcScoresButton />
      </div>

      {/* Legend */}
      <div className="flex items-center gap-4 text-xs text-gray-500">
        <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-green-500 inline-block" /> Score ≥70 (alta compatibilidad)</span>
        <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-yellow-500 inline-block" /> Score 40–69 (media)</span>
        <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-red-500 inline-block" /> Score &lt;40 (baja)</span>
      </div>

      {alliances.length === 0 ? (
        <div className="bg-gray-900 rounded-xl border border-gray-800 p-10 text-center">
          <Users2 className="h-10 w-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No hay alianzas registradas todavía.</p>
          <p className="text-gray-700 text-sm mt-1">Agregá alianzas desde la base de datos o el SQL editor.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {alliances.map((alliance) => (
            <AllianceCard key={alliance.id} alliance={alliance} />
          ))}
        </div>
      )}
    </div>
  )
}

function AllianceCard({ alliance }: { alliance: any }) {
  const score = alliance.score ?? 0

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-5 space-y-3 hover:border-gray-700 transition-colors">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold text-white text-base">{alliance.name}</h3>
          <span className="text-xs text-gray-500 capitalize">{alliance.type ?? 'Sin tipo'}</span>
        </div>
        <ScoreBadge score={score} />
      </div>

      {/* Status */}
      <div>
        <span className={`text-xs px-2 py-0.5 rounded-full ${statusStyle(alliance.status)}`}>
          {alliance.status ?? 'sin estado'}
        </span>
      </div>

      {/* Contact info */}
      {(alliance.contact_name || alliance.contact_email || alliance.contact_phone) && (
        <div className="space-y-1 pt-1 border-t border-gray-800">
          {alliance.contact_name && (
            <p className="text-sm text-gray-300 font-medium">{alliance.contact_name}</p>
          )}
          {alliance.contact_email && (
            <p className="text-xs text-gray-500 flex items-center gap-1.5">
              <Mail className="h-3 w-3" />{alliance.contact_email}
            </p>
          )}
          {alliance.contact_phone && (
            <p className="text-xs text-gray-500 flex items-center gap-1.5">
              <Phone className="h-3 w-3" />{alliance.contact_phone}
            </p>
          )}
        </div>
      )}

      {/* Neighborhoods */}
      {alliance.neighborhoods?.length > 0 && (
        <div className="flex items-start gap-1.5">
          <MapPin className="h-3.5 w-3.5 text-gray-600 mt-0.5 flex-shrink-0" />
          <p className="text-xs text-gray-500">{alliance.neighborhoods.join(', ')}</p>
        </div>
      )}

      {/* Ticket */}
      {alliance.min_ticket_usd && (
        <p className="text-xs text-gray-500">
          Ticket mínimo: <span className="text-gray-300 font-medium">USD {alliance.min_ticket_usd.toLocaleString()}</span>
        </p>
      )}

      {/* Pros / Cons */}
      {(alliance.pros?.length > 0 || alliance.cons?.length > 0) && (
        <div className="grid grid-cols-2 gap-2 pt-2 border-t border-gray-800">
          {alliance.pros?.length > 0 && (
            <div>
              <p className="text-xs font-medium text-green-400 mb-1">Pros</p>
              <ul className="space-y-0.5">
                {alliance.pros.slice(0, 3).map((p: string, i: number) => (
                  <li key={i} className="text-xs text-gray-500">+ {p}</li>
                ))}
              </ul>
            </div>
          )}
          {alliance.cons?.length > 0 && (
            <div>
              <p className="text-xs font-medium text-red-400 mb-1">Contras</p>
              <ul className="space-y-0.5">
                {alliance.cons.slice(0, 3).map((c: string, i: number) => (
                  <li key={i} className="text-xs text-gray-500">- {c}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function statusStyle(status: string) {
  switch (status) {
    case 'active': return 'bg-green-900 text-green-300'
    case 'prospect': return 'bg-yellow-900 text-yellow-300'
    case 'inactive': return 'bg-gray-800 text-gray-500'
    default: return 'bg-gray-800 text-gray-500'
  }
}
