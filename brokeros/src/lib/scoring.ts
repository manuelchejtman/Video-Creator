import { createClient } from './supabase/client'

export interface IcpProfile {
  min_ticket_usd: number
  preferred_neighborhoods: string[]
}

export async function getActiveIcp(): Promise<IcpProfile> {
  const supabase = createClient()
  const { data } = await supabase
    .from('agent_profiles')
    .select('min_ticket_usd, preferred_neighborhoods')
    .eq('is_active', true)
    .single()

  return {
    min_ticket_usd: data?.min_ticket_usd ?? 300000,
    preferred_neighborhoods: data?.preferred_neighborhoods ?? [],
  }
}

export function scoreAlliance(alliance: any, icp: IcpProfile): number {
  let score = 0

  // Ticket size match (40 pts)
  if (alliance.min_ticket_usd && alliance.min_ticket_usd >= icp.min_ticket_usd) {
    score += 40
  } else if (alliance.min_ticket_usd && alliance.min_ticket_usd >= icp.min_ticket_usd * 0.7) {
    score += 20
  }

  // Neighborhood overlap (40 pts)
  if (icp.preferred_neighborhoods.length > 0 && alliance.neighborhoods?.length > 0) {
    const overlap = alliance.neighborhoods.filter((n: string) =>
      icp.preferred_neighborhoods.includes(n)
    ).length
    const ratio = overlap / icp.preferred_neighborhoods.length
    score += Math.round(ratio * 40)
  } else {
    score += 20 // neutral if no neighborhood filter set
  }

  // Status bonus (20 pts)
  if (alliance.status === 'active') score += 20
  else if (alliance.status === 'prospect') score += 10

  return Math.min(score, 100)
}

export function scoreBuyer(buyer: any, icp: IcpProfile): number {
  let score = 0

  // Budget match (50 pts)
  if (buyer.max_budget_usd && buyer.max_budget_usd >= icp.min_ticket_usd) {
    score += 50
  } else if (buyer.max_budget_usd && buyer.max_budget_usd >= icp.min_ticket_usd * 0.8) {
    score += 25
  }

  // Neighborhood match (30 pts)
  if (icp.preferred_neighborhoods.length > 0 && buyer.preferred_neighborhoods?.length > 0) {
    const overlap = buyer.preferred_neighborhoods.filter((n: string) =>
      icp.preferred_neighborhoods.includes(n)
    ).length
    score += overlap > 0 ? 30 : 0
  } else {
    score += 15
  }

  // Status (20 pts)
  if (buyer.status === 'active') score += 20
  else if (buyer.status === 'warm') score += 10

  return Math.min(score, 100)
}

export function scoreOwner(owner: any, icp: IcpProfile): number {
  let score = 0

  // Price match (50 pts)
  if (owner.property_price_usd && owner.property_price_usd >= icp.min_ticket_usd) {
    score += 50
  } else if (owner.property_price_usd && owner.property_price_usd >= icp.min_ticket_usd * 0.8) {
    score += 25
  }

  // Neighborhood (30 pts)
  if (icp.preferred_neighborhoods.length > 0 && owner.property_neighborhood) {
    if (icp.preferred_neighborhoods.includes(owner.property_neighborhood)) {
      score += 30
    }
  } else {
    score += 15
  }

  // Status (20 pts)
  if (owner.status === 'active') score += 20
  else if (owner.status === 'listed') score += 10

  return Math.min(score, 100)
}
