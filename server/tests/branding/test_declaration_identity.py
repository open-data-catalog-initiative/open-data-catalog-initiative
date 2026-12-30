"""Only ODCI extensions can supply product mappings and contract approvals."""

import pytest
from fastapi import HTTPException

from app.data_products.publication_declaration import extension
from app.data_use_contracts.odcs_extension import custom_property, custom_value


def test_catalog_namespace() -> None:
    # Products and contract approvals must recognize only their own vendor.
    entry = custom_property("contractScope", {})
    assert entry["vendor"] == "odci"
    assert custom_value({"customProperties": [entry]}, "contractScope") == {}
    assert extension([{"vendor": "odci", "property": "odci", "value": {}}]) == {}

    # Matching names alone cannot authorize third-party mappings or approvals.
    with pytest.raises(HTTPException):
        extension([{"vendor": "other", "property": "other", "value": {}}])
    with pytest.raises(HTTPException):
        custom_value(
            {"customProperties": [{**entry, "vendor": "other"}]}, "contractScope"
        )

    # A revision carrying two competing scopes must still fail validation.
    with pytest.raises(HTTPException) as error:
        custom_value({"customProperties": [entry, entry]}, "contractScope")
    assert error.value.status_code == 422
