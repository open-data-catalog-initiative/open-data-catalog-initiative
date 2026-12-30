import { request } from './auth'
import type { OdciCatalogOptions } from './generated/odci_catalog_options'
import type { OdciCatalogSettings } from './generated/odci_catalog_settings'
import type { OdciCatalogUpdate } from './generated/odci_catalog_update'

// Keep assignments and live Unity Catalog inventory scoped to the Source registration.
const path = (sourceId: number) => `/source-systems/${sourceId}/odci-catalogs`

export const getOdciCatalogSettings = (sourceId: number) =>
  request<OdciCatalogSettings>(path(sourceId), 'GET')

export const getOdciCatalogOptions = (sourceId: number) =>
  request<OdciCatalogOptions>(`${path(sourceId)}/available`, 'GET')

export const saveOdciCatalogSettings = (sourceId: number, data: OdciCatalogUpdate) =>
  request<OdciCatalogSettings>(path(sourceId), 'PUT', data)
