'use client'

import { useState } from 'react'
import { RefreshCw } from 'lucide-react'
import { recalcAllianceScores } from './actions'

export default function RecalcScoresButton() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<string | null>(null)

  async function handleClick() {
    setLoading(true)
    setResult(null)
    try {
      const res = await recalcAllianceScores()
      setResult(res.message)
    } catch (e) {
      setResult('Error al recalcular scores')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex items-center gap-3">
      {result && (
        <span className="text-xs text-gray-400">{result}</span>
      )}
      <button
        onClick={handleClick}
        disabled={loading}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-sm font-medium text-white transition-colors"
      >
        <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
        {loading ? 'Recalculando...' : 'Recalcular scores'}
      </button>
    </div>
  )
}
