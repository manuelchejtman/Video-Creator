export interface Organization {
  id: string
  name: string
  created_at: string
}

export interface UserProfile {
  id: string
  org_id: string
  full_name: string
  role: string
  email: string
  created_at: string
}

export interface AgentProfile {
  id: string
  org_id: string
  user_id: string | null
  name: string
  is_active: boolean
  min_ticket_usd: number | null
  preferred_neighborhoods: string[] | null
  focus_property_types: string[] | null
  notes: string | null
  created_at: string
  updated_at: string
}

export interface Alliance {
  id: string
  org_id: string
  name: string
  type: string
  contact_name: string | null
  contact_email: string | null
  contact_phone: string | null
  neighborhoods: string[] | null
  min_ticket_usd: number | null
  score: number | null
  pros: string[] | null
  cons: string[] | null
  status: string
  notes: string | null
  created_at: string
  updated_at: string
}

export interface Buyer {
  id: string
  org_id: string
  name: string
  email: string | null
  phone: string | null
  min_budget_usd: number | null
  max_budget_usd: number | null
  preferred_neighborhoods: string[] | null
  property_types: string[] | null
  score: number | null
  status: string
  notes: string | null
  created_at: string
  updated_at: string
}

export interface Owner {
  id: string
  org_id: string
  name: string
  email: string | null
  phone: string | null
  property_address: string | null
  property_neighborhood: string | null
  property_price_usd: number | null
  score: number | null
  status: string
  notes: string | null
  created_at: string
  updated_at: string
}

export interface IntelligenceItem {
  id: string
  org_id: string
  title: string
  content: string | null
  source: string | null
  category: string | null
  tags: string[] | null
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  org_id: string
  contact_name: string | null
  contact_type: string | null
  direction: 'in' | 'out'
  content: string | null
  channel: string | null
  read_at: string | null
  created_at: string
}

export interface CalendarEvent {
  id: string
  org_id: string
  title: string
  description: string | null
  start_at: string
  end_at: string | null
  event_type: string | null
  contact_name: string | null
  created_at: string
}

export interface Metric {
  id: string
  org_id: string
  metric_name: string
  metric_value: number
  metric_date: string
  created_at: string
}

export interface IntakeLead {
  id: string
  org_id: string
  name: string
  email: string | null
  phone: string | null
  source: string | null
  property_interest: string | null
  budget_usd: number | null
  neighborhood: string | null
  status: string
  notes: string | null
  created_at: string
  updated_at: string
}
