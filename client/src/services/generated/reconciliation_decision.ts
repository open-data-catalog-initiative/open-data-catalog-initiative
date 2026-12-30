export interface ReconciliationDecision {
  decision: "confirm_source_removal" | "retire_from_odci"
  evidence: string
  token: string
}
