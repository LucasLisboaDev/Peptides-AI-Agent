from app.services.peptide_catalog import PeptideCatalog


def test_bpc157_catalog_record_loads():
    peptide = PeptideCatalog().get("bpc-157")
    assert peptide.primary_name == "BPC-157"
    assert peptide.regulatory_status == "gray_zone"
