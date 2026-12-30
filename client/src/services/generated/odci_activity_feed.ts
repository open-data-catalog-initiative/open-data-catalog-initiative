import type { OdciActivityFeedItem } from './odci_activity_feed_item'
import type { OdciActivitySummary } from './odci_activity_summary'

export interface OdciActivityFeed {
  items: OdciActivityFeedItem[]
  total: number
  summary: OdciActivitySummary
}
