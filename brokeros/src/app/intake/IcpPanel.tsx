'use client'

import { useState } from 'react'
import { Check, Plus, ChevronDown, ChevronUp } from 'lucide-react'
import { activateIcp, createAgentProfile } from './actions'

interface AgentProfile {
  id: string
  name: string
  is_active: boolean
  min_ticket_usd: number | null
  preferred_neighborhoods: string[] | null
  focus_property_types: string[] | null
  notes: string | null
}

export default function IcpPanel({ agentProfiles }: { agentProfiles: AgentProfile[] }) {
  const [profiles, setProfiles] = useState<AgentProfile[]>(agentProfiles)
  const [loading, setLoading] = useState<string | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [msg, setMsg] = useState<string | null>(null)

  const active = profiles.find((p) => p.is_active)

  async function handleActivate(id: string) {
    setLoading(id)
    setMsg(null)
    try {
      await activateIcp(id)
      setProfiles((prev) =>
        prev.map((p) => ({ ...p, is_active: p.id === id }))
      )
      setMsg('ICP activado correctamente.')
    } catch {
      setMsg('Error al activar el ICP.')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div className="space-y-4">
      {/* Active ICP summary */}
      {active ? (
        <div className="bg-blue-950 border border-blue-700 rounded-lg p-4 space-y-2">
          <div className="flex items-center gap-2">
            <Check className="h-4 w-4 text-blue-400" />
            <span className="text-sm font-semibold text-blue-200">ICP activo: {active.name}</span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-gray-400">
            <div>
              <span className="text-gray-500">Ticket mínimo:</span>{' '}
              <span className="text-white font-medium">
                USD {active.min_ticket_usd?.toLocaleString() ?? '300,000 (default)'}
              </span>
            </div>
            {active.preferred_neighborhoods && active.preferred_neighborhoods.length > 0 && (
              <div>
                <span className="text-gray-500">Barrios:</span>{' '}
                <span className="text-white">{active.preferred_neighborhoods.join(', ')}</span>
              </div>
            )}
            {active.focus_property_types && active.focus_property_types.length > 0 && (
              <div>
                <span className="text-gray-500">Tipos:</span>{' '}
                <span className="text-white">{active.focus_property_types.join(', ')}</span>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="bg-yellow-950 border border-yellow-800 rounded-lg p-4">
          <p className="text-sm text-yellow-300">
            Sin ICP activo. El scoring usará ticket mínimo de USD 300,000 por defecto.
          </p>
        </div>
      )}

      {msg && (
        <p className="text-xs text-green-400">{msg}</p>
      )}

      {/* Profile list */}
      {profiles.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs text-gray-500 uppercase tracking-wider">Perfiles disponibles</p>
          {profiles.map((p) => (
            <div
              key={p.id}
              className={`flex items-center justify-between p-3 rounded-lg border ${
                p.is_active ? 'border-blue-700 bg-blue-950/30' : 'border-gray-800 bg-gray-800/30'
              }`}
            >
              <div>
                <p className="text-sm text-white font-medium">{p.name}</p>
                <p className="text-xs text-gray-500">
                  USD {p.min_ticket_usd?.toLocaleString() ?? '—'}
                  {p.preferred_neighborhoods?.length ? ` · ${p.preferred_neighborhoods.slice(0, 2).join(', ')}` : ''}
                </p>
              </div>
              {p.is_active ? (
                <span className="text-xs px-2 py-1 bg-blue-600 text-white rounded-full font-medium">
                  Activo
                </span>
              ) : (
                <button
                  onClick={() => handleActivate(p.id)}
                  disabled={loading === p.id}
                  className="text-xs px-3 py-1 bg-gray-700 hover:bg-blue-700 text-gray-300 hover:text-white rounded-full transition-colors disabled:opacity-50"
                >
                  {loading === p.id ? 'Activando...' : 'Activar como ICP'}
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {/* New profile form toggle */}
      <button
        onClick={() => setShowForm((v) => !v)}
        className="flex items-center gap-2 text-sm text-blue-400 hover:text-blue-300 transition-colors"
      >
        <Plus className="h-4 w-4" />
        Crear nuevo perfil ICP
        {showForm ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
      </button>

      {showForm && (
        <NewProfileForm
          onCreated={(p) => {
            setProfiles((prev) => [p, ...prev])
            setShowForm(false)
          }}
        />
      )}
    </div>
  )
}

function NewProfileForm({ onCreated }: { onCreated: (p: AgentProfile) => void }) {
  const [form, setForm] = useState({
    name: '',
    min_ticket_usd: '',
    preferred_neighborhoods: '',
    focus_property_types: '',
    notes: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!form.name.trim()) { setError('El nombre es obligatorio.'); return }
    setLoading(true)
    setError(null)
    try {
      const result = await createAgentProfile({
        name: form.name.trim(),
        min_ticket_usd: form.min_ticket_usd ? parseInt(form.min_ticket_usd) : null,
        preferred_neighborhoods: form.preferred_neighborhoods
          ? form.preferred_neighborhoods.split(',').map((s) => s.trim()).filter(Boolean)
          : null,
        focus_property_types: form.focus_property_types
          ? form.focus_property_types.split(',').map((s) => s.trim()).filter(Boolean)
          : null,
        notes: form.notes || null,
      })
      onCreated(result)
    } catch (e: any) {
      setError(e.message ?? 'Error al crear el perfil.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-gray-800 rounded-lg p-4 space-y-3">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div>
          <label className="text-xs text-gray-400 block mb-1">Nombre del perfil *</label>
          <input
            value={form.name}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="Ej: ICP 2024 Premium"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Ticket mínimo (USD)</label>
          <input
            type="number"
            value={form.min_ticket_usd}
            onChange={(e) => setForm((f) => ({ ...f, min_ticket_usd: e.target.value }))}
            className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="300000"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Barrios preferidos (separados por coma)</label>
          <input
            value={form.preferred_neighborhoods}
            onChange={(e) => setForm((f) => ({ ...f, preferred_neighborhoods: e.target.value }))}
            className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="Palermo, Recoleta, Belgrano"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Tipos de propiedad (separados por coma)</label>
          <input
            value={form.focus_property_types}
            onChange={(e) => setForm((f) => ({ ...f, focus_property_types: e.target.value }))}
            className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="departamento, PH, casa"
          />
        </div>
      </div>
      <div>
        <label className="text-xs text-gray-400 block mb-1">Notas</label>
        <textarea
          value={form.notes}
          onChange={(e) => setForm((f) => ({ ...f, notes: e.target.value }))}
          rows={2}
          className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600 resize-none"
          placeholder="Notas opcionales..."
        />
      </div>
      {error && <p className="text-xs text-red-400">{error}</p>}
      <div className="flex gap-2">
        <button
          type="submit"
          disabled={loading}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg disabled:opacity-50 transition-colors"
        >
          {loading ? 'Guardando...' : 'Crear perfil'}
        </button>
      </div>
    </form>
  )
}
