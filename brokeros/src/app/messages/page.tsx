import { createClient } from '@/lib/supabase/server'
import { MessageSquare, ArrowDownLeft, ArrowUpRight } from 'lucide-react'

export const dynamic = 'force-dynamic'

export default async function MessagesPage() {
  let messages: any[] = []

  try {
    const supabase = createClient()
    const { data } = await supabase
      .from('messages')
      .select('*')
      .order('created_at', { ascending: false })
      .limit(100)
    messages = data ?? []
  } catch {
    // empty state
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <MessageSquare className="h-6 w-6 text-green-400" />
        <div>
          <h1 className="text-2xl font-bold text-white">Mensajes</h1>
          <p className="text-gray-400 text-sm">{messages.length} registros</p>
        </div>
      </div>

      {messages.length === 0 ? (
        <div className="bg-gray-900 rounded-xl border border-gray-800 p-10 text-center">
          <MessageSquare className="h-10 w-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No hay mensajes registrados.</p>
        </div>
      ) : (
        <div className="space-y-2">
          {messages.map((msg) => (
            <MessageRow key={msg.id} msg={msg} />
          ))}
        </div>
      )}
    </div>
  )
}

function MessageRow({ msg }: { msg: any }) {
  const isIn = msg.direction === 'in'

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4 flex items-start gap-4 hover:border-gray-700 transition-colors">
      <div className={`p-1.5 rounded-full flex-shrink-0 ${isIn ? 'bg-green-900' : 'bg-blue-900'}`}>
        {isIn
          ? <ArrowDownLeft className="h-4 w-4 text-green-400" />
          : <ArrowUpRight className="h-4 w-4 text-blue-400" />
        }
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-3 mb-1">
          <p className="text-sm font-medium text-white">
            {msg.contact_name ?? 'Contacto desconocido'}
          </p>
          <div className="flex items-center gap-2 flex-shrink-0">
            {msg.channel && (
              <span className="text-xs px-1.5 py-0.5 rounded bg-gray-800 text-gray-500">
                {msg.channel}
              </span>
            )}
            <span className="text-xs text-gray-600">
              {new Date(msg.created_at).toLocaleString('es-AR', {
                day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
              })}
            </span>
          </div>
        </div>
        <p className="text-sm text-gray-400 line-clamp-2">{msg.content ?? '—'}</p>
        {msg.contact_type && (
          <p className="text-xs text-gray-600 mt-1">{msg.contact_type}</p>
        )}
      </div>
    </div>
  )
}
