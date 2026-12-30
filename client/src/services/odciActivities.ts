import { request } from './auth'
import type { OdciActivityFeed } from './generated/odci_activity_feed'
import type { OdciRecentActivity } from './generated/odci_recent_activity'

export type { OdciActivityFeedItem } from './generated/odci_activity_feed_item'
export type { OdciActivityFeed } from './generated/odci_activity_feed'
export type { OdciRecentActivity } from './generated/odci_recent_activity'

export const listRecentOdciActivities = () =>
  request<OdciRecentActivity[]>('/odci-activities/recent', 'GET')

export interface OdciActivityFeedFilters {
  offset: number
  limit: number
  days: number | null
  eventType: OdciActivityFeed['items'][number]['event_type'] | null
  search: string
}

export const listOdciActivityFeed = (filters: OdciActivityFeedFilters, signal?: AbortSignal) => {
  const query = new URLSearchParams({
    offset: String(filters.offset),
    limit: String(filters.limit),
    days: String(filters.days ?? 0),
  })
  if (filters.eventType) query.set('event_type', filters.eventType)
  if (filters.search) query.set('search', filters.search)

  return request<OdciActivityFeed>(
    `/odci-activities/feed?${query.toString()}`,
    'GET',
    undefined,
    undefined,
    signal,
  )
}
