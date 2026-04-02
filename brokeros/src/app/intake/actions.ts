'use server'

import { createClient } from '@/lib/supabase/server'

export async function activateIcp(profileId: string) {
  const supabase = createClient()

  // First deactivate all
  const { error: deactivateErr } = await supabase
    .from('agent_profiles')
    .update({ is_active: false })
    .neq('id', 'none') // update all rows

  if (deactivateErr) throw new Error(deactivateErr.message)

  // Then activate the selected one
  const { error: activateErr } = await supabase
    .from('agent_profiles')
    .update({ is_active: true, updated_at: new Date().toISOString() })
    .eq('id', profileId)

  if (activateErr) throw new Error(activateErr.message)
}

export async function createAgentProfile(data: {
  name: string
  min_ticket_usd: number | null
  preferred_neighborhoods: string[] | null
  focus_property_types: string[] | null
  notes: string | null
}) {
  const supabase = createClient()

  const { data: profile, error } = await supabase
    .from('agent_profiles')
    .insert({
      name: data.name,
      min_ticket_usd: data.min_ticket_usd,
      preferred_neighborhoods: data.preferred_neighborhoods,
      focus_property_types: data.focus_property_types,
      notes: data.notes,
      is_active: false,
    })
    .select()
    .single()

  if (error) throw new Error(error.message)
  return profile
}

export async function createIntakeLead(data: {
  name: string
  email: string | null
  phone: string | null
  source: string | null
  property_interest: string | null
  budget_usd: number | null
  neighborhood: string | null
  notes: string | null
}) {
  const supabase = createClient()

  const { error } = await supabase
    .from('intake_leads')
    .insert({
      name: data.name,
      email: data.email,
      phone: data.phone,
      source: data.source,
      property_interest: data.property_interest,
      budget_usd: data.budget_usd,
      neighborhood: data.neighborhood,
      notes: data.notes,
      status: 'new',
    })

  if (error) throw new Error(error.message)
}
