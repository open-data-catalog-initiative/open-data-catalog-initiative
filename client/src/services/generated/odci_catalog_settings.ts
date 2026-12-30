import type { OdciCatalogRow } from './odci_catalog_row'

export interface OdciCatalogSettings {
  revision: string
  domains: OdciCatalogRow[]
}
