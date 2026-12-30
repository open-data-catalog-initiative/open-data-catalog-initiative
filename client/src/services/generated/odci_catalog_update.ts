import type { OdciCatalogRow } from './odci_catalog_row'

export interface OdciCatalogUpdate {
  revision: string
  domains: OdciCatalogRow[]
}
