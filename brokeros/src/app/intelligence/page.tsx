import { createClient } from '@/lib/supabase/server'
import { Brain, Tag, Search } from 'lucide-react'

export const dynamic = 'force-dynamic'

export default async function IntelligencePage() {
  let items: any[] = []
  let categories: string[] = []

  try {
    const supabase = createClient()
    const { data } = await supabase
      .from('intelligence_items')
      .select('*')
      .order('created_at', { ascending: false })
    items = data ?? []
    categories = [...new Set(items.map((i) => i.category).filter(Boolean))]
  } catch {
    // empty state
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <Brain className="h-6 w-6 text-purple-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Inteligencia de mercado</h1>
          <p className="text-gray-400 text-sm">{items.length} registros</p>
        </div>
      </div>

      {categories.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {categories.map((cat) => (
            <span
              key={cat}
              className="text-xs px-2.5 py-1 rounded-full bg-gray-800 text-gray-400 border border-gray-700"
            >
              {cat}
            </span>
          ))}
        </div>
      )}

      {items.length === 0 ? (
        <div className="bg-gray-900 rounded-xl border border-gray-800 p-10 text-center">
          <Brain className="h-10 w-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No hay registros de inteligencia todavía.</p>
          <p className="text-gray-700 text-sm mt-1">Agregá items desde el SQL editor de Supabase.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <IntelligenceCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </div>
  )
}

function IntelligenceCard({ item }: { item: any }) {
  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-5 space-y-2 hover:border-gray-700 transition-colors">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold text-white">{item.title}</h3>
        <div className="flex items-center gap-2 flex-shrink-0">
          {item.category && (
            <span className="text-xs px-2 py-0.5 rounded-full bg-purple-900 text-purple-300">
              {item.category}
            </span>
          )}
        </div>
      </div>

      {item.content && (
        <p className="text-sm text-gray-400 leading-relaxed line-clamp-3">{item.content}</p>
      )}

      <div className="flex items-center gap-4 pt-1">
        {item.source && (
          <span className="text-xs text-gray-600 flex items-center gap-1">
            <Search className="h-3 w-3" />
            {item.source}
          </span>
        )}
        {item.tags?.length > 0 && (
          <span className="text-xs text-gray-600 flex items-center gap-1">
            <Tag className="h-3 w-3" />
            {item.tags.join(', ')}
          </span>
        )}
        <span className="text-xs text-gray-700 ml-auto">
          {new Date(item.created_at).toLocaleDateString('es-AR')}
        </span>
      </div>
    </div>
  )
}
