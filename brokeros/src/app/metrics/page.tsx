import { createClient } from '@/lib/supabase/server'
import { BarChart3, TrendingUp, TrendingDown } from 'lucide-react'

export const dynamic = 'force-dynamic'

export default async function MetricsPage() {
  let metrics: any[] = []

  try {
    const supabase = createClient()
    const { data } = await supabase
      .from('metrics')
      .select('*')
      .order('metric_date', { ascending: false })
      .limit(200)
    metrics = data ?? []
  } catch {
    // empty state
  }

  // Group by metric_name
  const grouped: Record<string, any[]> = {}
  for (const m of metrics) {
    if (!grouped[m.metric_name]) grouped[m.metric_name] = []
    grouped[m.metric_name].push(m)
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <BarChart3 className="h-6 w-6 text-purple-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Métricas</h1>
          <p className="text-gray-400 text-sm">{metrics.length} registros · {Object.keys(grouped).length} métricas</p>
        </div>
      </div>

      {metrics.length === 0 ? (
        <div className="bg-gray-900 rounded-xl border border-gray-800 p-10 text-center">
          <BarChart3 className="h-10 w-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No hay métricas registradas.</p>
          <p className="text-gray-700 text-sm mt-1">Insertá métricas en la tabla <code className="text-gray-600">metrics</code> de Supabase.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {Object.entries(grouped).map(([name, records]) => (
            <MetricCard key={name} name={name} records={records} />
          ))}
        </div>
      )}
    </div>
  )
}

function MetricCard({ name, records }: { name: string; records: any[] }) {
  const sorted = [...records].sort(
    (a, b) => new Date(b.metric_date).getTime() - new Date(a.metric_date).getTime()
  )
  const latest = sorted[0]
  const previous = sorted[1]
  const trend = previous
    ? latest.metric_value - previous.metric_value
    : null

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-5">
      <div className="flex items-start justify-between mb-4">
        <h3 className="font-semibold text-white capitalize">{name}</h3>
        {trend !== null && (
          <div className={`flex items-center gap-1 text-xs font-medium ${trend >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {trend >= 0
              ? <TrendingUp className="h-3.5 w-3.5" />
              : <TrendingDown className="h-3.5 w-3.5" />
            }
            {trend >= 0 ? '+' : ''}{trend.toLocaleString()}
          </div>
        )}
      </div>

      <p className="text-3xl font-bold text-white mb-1">
        {latest.metric_value.toLocaleString()}
      </p>
      <p className="text-xs text-gray-500 mb-4">
        {new Date(latest.metric_date).toLocaleDateString('es-AR')}
      </p>

      {/* Last 5 records */}
      <div className="space-y-1.5 border-t border-gray-800 pt-3">
        {sorted.slice(0, 5).map((m) => (
          <div key={m.id} className="flex items-center justify-between text-xs">
            <span className="text-gray-600">{new Date(m.metric_date).toLocaleDateString('es-AR')}</span>
            <span className="text-gray-400 font-mono">{m.metric_value.toLocaleString()}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
