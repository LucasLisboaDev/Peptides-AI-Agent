import asyncio

from app.data_sources.nppes import SPECIALTY_TAXONOMY, parse_providers
from app.models.domain import ClinicianSpecialty, Provider
from app.services.provider_finder import ProviderFinder


SAMPLE_PAYLOAD = {
    "result_count": 2,
    "results": [
        {
            "number": 1234567890,
            "enumeration_type": "NPI-1",
            "basic": {
                "first_name": "Jane",
                "last_name": "Doe",
                "credential": "MD",
            },
            "taxonomies": [
                {"desc": "Endocrinology, Diabetes & Metabolism", "primary": True, "state": "FL"},
                {"desc": "Internal Medicine", "primary": False, "state": "FL"},
            ],
            "addresses": [
                {
                    "address_purpose": "MAILING",
                    "address_1": "PO Box 1",
                    "city": "MIAMI",
                    "state": "FL",
                    "postal_code": "33101",
                },
                {
                    "address_purpose": "LOCATION",
                    "address_1": "100 Biscayne Blvd",
                    "address_2": "Suite 200",
                    "city": "MIAMI",
                    "state": "FL",
                    "postal_code": "33132",
                    "telephone_number": "305-555-0100",
                },
            ],
        },
        {
            "number": 9876543210,
            "enumeration_type": "NPI-2",
            "basic": {"organization_name": "South Florida Sports Medicine Group"},
            "taxonomies": [{"desc": "Sports Medicine", "primary": True, "state": "FL"}],
            "addresses": [
                {
                    "address_purpose": "LOCATION",
                    "address_1": "200 Ocean Dr",
                    "city": "MIRAMAR",
                    "state": "FL",
                    "postal_code": "33025",
                    "telephone_number": "954-555-0199",
                }
            ],
        },
    ],
}


def test_parse_individual_provider():
    providers = parse_providers(SAMPLE_PAYLOAD)
    assert len(providers) == 2
    doc = providers[0]
    assert doc.npi == "1234567890"
    assert doc.name == "Jane Doe"
    assert doc.entity_type == "individual"
    assert doc.credential == "MD"
    assert doc.primary_specialty == "Endocrinology, Diabetes & Metabolism"
    # The practice LOCATION address wins over the mailing address.
    assert doc.address_line == "100 Biscayne Blvd Suite 200"
    assert doc.postal_code == "33132"
    assert doc.phone == "305-555-0100"
    assert doc.profile_url.endswith("/1234567890")


def test_parse_organization_provider():
    org = parse_providers(SAMPLE_PAYLOAD)[1]
    assert org.entity_type == "organization"
    assert org.name == "South Florida Sports Medicine Group"
    assert org.city == "MIRAMAR"


def test_every_specialty_has_a_taxonomy():
    # The closed set must stay fully mapped, or a search could fall through.
    for specialty in ClinicianSpecialty:
        assert specialty in SPECIALTY_TAXONOMY


def test_finder_wraps_results_with_disclaimer():
    class FakeClient:
        async def search(self, specialty, state, city=None, postal_code=None, limit=20):
            return parse_providers(SAMPLE_PAYLOAD)

    finder = ProviderFinder(client=FakeClient())
    result = asyncio.run(
        finder.find(ClinicianSpecialty.ENDOCRINOLOGY, state="fl", city="Miami")
    )
    assert result.count == 2
    assert result.state == "FL"
    assert "not an endorsement" in result.disclaimer
    assert isinstance(result.providers[0], Provider)


def test_geocoder_parse_coordinates():
    from app.data_sources.geocoder import parse_coordinates

    sample = {
        "result": {
            "addressMatches": [
                {"coordinates": {"x": -80.19366, "y": 25.77427}}
            ]
        }
    }
    assert parse_coordinates(sample) == (25.77427, -80.19366)
    assert parse_coordinates({"result": {"addressMatches": []}}) is None
    assert parse_coordinates({}) is None
