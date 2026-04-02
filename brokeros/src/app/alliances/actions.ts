'use server'

import { createClient } from '@/lib/supabase/server'
import { getActiveIcp, scoreAlliance } from '@/lib/scoring'

export async function recalcAllianceScores(): Promise<{ message: string }> {
  const supabase = createClient()

  const icp = await getActiveIcp()

  const { data: alliances, error } = await supabase
    .from('alliances')
    .select('*')

  if (error || !alliances?.length) {
    return { message: 'No hay alianzas para recalcular.' }
  }

  const updates = alliances.map((a) => ({
    id: a.id,
    score: scoreAlliance(a, icp),
  }))

  for (const u of updates) {
    await supabase
      .from('alliances')
      .update({ score: u.score })
      .eq('id', u.id)
  }

  return { message: `${updates.length} alianzas actualizadas con ICP min $${icp.min_ticket_usd.toLocaleString()}` }
}
