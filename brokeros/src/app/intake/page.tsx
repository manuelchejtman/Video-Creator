import { createClient } from '@/lib/supabase/server'
import { UserPlus, Target } from 'lucide-react'
import IntakeLeadForm from './IntakeLeadForm'
import IcpPanel from './IcpPanel'

export const dynamic = 'force-dynamic'

export default async function IntakePage() {
  let leads: any[] = []
  let agentProfiles: any[] = []

  try {
    const supabase = createClient()
    const [leadsRes, profilesRes] = await Promise.all([
      supabase
        .from('intake_leads')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(50),
      supabase
        .from('agent_profiles')
        .select('*')
        .order('created_at', { ascending: false }),
    ])
    leads = leadsRes.data ?? []
    agentProfiles = profilesRes.data ?? []
  } catch {
    // empty state
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div className="flex items-center gap-3">
        <UserPlus className="h-6 w-6 text-yellow-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Intake de leads</h1>
          <p className="text-gray-400 text-sm">{leads.length} leads registrados</p>
        </div>
      </div>

      {/* ICP Panel */}
      <section className="bg-gray-900 rounded-xl border border-blue-800 p-6">
        <div className="flex items-center gap-2 mb-5">
          <Target className="h-5 w-5 text-blue-400" />
          <h2 className="text-lg font-semibold text-white">Perfil ICP activo</h2>
          <span className="text-xs text-gray-500 ml-1">(Ideal Customer Profile)</span>
        </div>
        <IcpPanel agentProfiles={agentProfiles} />
      </section>

      {/* New lead form */}
      <section className="bg-gray-900 rounded-xl border border-gray-800 p-6">
        <h2 className="text-lg font-semibold text-white mb-5">Registrar nuevo lead</h2>
        <IntakeLeadForm />
      </section>

      {/* Leads list */}
      {leads.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider">Leads recientes</h2>
          {leads.map((lead) => (
            <LeadRow key={lead.id} lead={lead} />
          ))}
        </section>
      )}
    </div>
  )
}

function LeadRow({ lead }: { lead: any }) {
  const statusColors: Record<string, string> = {
    new: 'bg-blue-900 text-blue-300',
    contacted: 'bg-yellow-900 text-yellow-300',
    qualified: 'bg-green-900 text-green-300',
    lost: 'bg-red-900 text-red-300',
  }
  const colorClass = statusColors[lead.status] ?? 'bg-gray-800 text-gray-400'

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4 flex items-center justify-between gap-4 hover:border-gray-700 transition-colors">
      <div>
        <p className="text-sm font-semibold text-white">{lead.name}</p>
        <p className="text-xs text-gray-500">
          {lead.source ?? 'Sin fuente'} · {lead.neighborhood ?? 'Sin barrio'}
          {lead.budget_usd ? ` · USD ${lead.budget_usd.toLocaleString()}` : ''}
        </p>
        {lead.notes && (
          <p className="text-xs text-gray-600 mt-1 line-clamp-1">{lead.notes}</p>
        )}
      </div>
      <div className="flex items-center gap-3 flex-shrink-0">
        <span className={`text-xs px-2 py-0.5 rounded-full ${colorClass}`}>
          {lead.status}
        </span>
        <span className="text-xs text-gray-600">
          {new Date(lead.created_at).toLocaleDateString('es-AR')}
        </span>
      </div>
    </div>
  )
}
