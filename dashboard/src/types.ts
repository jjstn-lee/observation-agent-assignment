export interface Citation {
  file_path: string
  verbatim_quote: string
  relevance: string
  citation_valid?: boolean
}

export interface Process {
  id: string
  name: string
  description: string
  batch_sources: number[]
  thread_ids: string[]
  email_count: number
  participants: string[]
  frequency: "daily" | "weekly" | "monthly" | "ad hoc"
  hours_per_month: number
  dollars_per_month: number
  hours_reasoning: string
  automation_potential: "high" | "medium" | "low"
  artifact_type: string
  artifact_description: string
  citations: Citation[]
}

export interface WeakSignal {
  observation: string
  batch_sources: number[]
  citations: Citation[]
}

export interface ValidationReport {
  validated_at: string
  total_citations: number
  valid_citations: number
  invalid_citations: number
  pass_rate: number
}

export interface Report {
  synthesized_at: string
  batch_count: number
  process_count: number
  total_hours_per_month: number
  total_dollars_per_month: number
  processes: Process[]
  weak_signals: WeakSignal[]
}
