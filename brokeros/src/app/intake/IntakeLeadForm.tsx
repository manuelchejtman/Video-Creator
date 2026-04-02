'use client'

import { useState } from 'react'
import { createIntakeLead } from './actions'

export default function IntakeLeadForm() {
  const [form, setForm] = useState({
    name: '',
    email: '',
    phone: '',
    source: '',
    property_interest: '',
    budget_usd: '',
    neighborhood: '',
    notes: '',
  })
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function set(field: string) {
    return (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
      setForm((f) => ({ ...f, [field]: e.target.value }))
    }
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!form.name.trim()) { setError('El nombre es obligatorio.'); return }
    setLoading(true)
    setError(null)
    setSuccess(false)
    try {
      await createIntakeLead({
        name: form.name.trim(),
        email: form.email || null,
        phone: form.phone || null,
        source: form.source || null,
        property_interest: form.property_interest || null,
        budget_usd: form.budget_usd ? parseInt(form.budget_usd) : null,
        neighborhood: form.neighborhood || null,
        notes: form.notes || null,
      })
      setSuccess(true)
      setForm({ name: '', email: '', phone: '', source: '', property_interest: '', budget_usd: '', neighborhood: '', notes: '' })
    } catch (e: any) {
      setError(e.message ?? 'Error al registrar el lead.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="text-xs text-gray-400 block mb-1">Nombre *</label>
          <input
            value={form.name}
            onChange={set('name')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="Juan Pérez"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Email</label>
          <input
            type="email"
            value={form.email}
            onChange={set('email')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="juan@email.com"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Teléfono</label>
          <input
            value={form.phone}
            onChange={set('phone')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="+54 9 11 ..."
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Fuente</label>
          <select
            value={form.source}
            onChange={set('source')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-600"
          >
            <option value="">Seleccionar...</option>
            <option value="referido">Referido</option>
            <option value="portal">Portal inmobiliario</option>
            <option value="instagram">Instagram</option>
            <option value="linkedin">LinkedIn</option>
            <option value="directo">Contacto directo</option>
            <option value="evento">Evento</option>
            <option value="otro">Otro</option>
          </select>
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Interés de propiedad</label>
          <input
            value={form.property_interest}
            onChange={set('property_interest')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="3 amb. en Palermo"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Presupuesto (USD)</label>
          <input
            type="number"
            value={form.budget_usd}
            onChange={set('budget_usd')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="250000"
          />
        </div>
        <div>
          <label className="text-xs text-gray-400 block mb-1">Barrio de interés</label>
          <input
            value={form.neighborhood}
            onChange={set('neighborhood')}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600"
            placeholder="Palermo"
          />
        </div>
      </div>
      <div>
        <label className="text-xs text-gray-400 block mb-1">Notas</label>
        <textarea
          value={form.notes}
          onChange={set('notes')}
          rows={3}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-blue-600 resize-none"
          placeholder="Contexto adicional del lead..."
        />
      </div>

      {error && <p className="text-sm text-red-400">{error}</p>}
      {success && <p className="text-sm text-green-400">Lead registrado correctamente.</p>}

      <button
        type="submit"
        disabled={loading}
        className="px-5 py-2.5 bg-yellow-600 hover:bg-yellow-700 text-white text-sm font-semibold rounded-lg disabled:opacity-50 transition-colors"
      >
        {loading ? 'Registrando...' : 'Registrar lead'}
      </button>
    </form>
  )
}
