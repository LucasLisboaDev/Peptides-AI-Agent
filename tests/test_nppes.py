import asyncio

from app.data_sources.nppes import SPECIALTY_TAXONOMY, parse_providers
from app.data_sources.zip_geocoder import parse_zip, zip5
from app.models.domain import ClinicianSpecialty, Provider
from app.services.geo import haversine_miles
from app.services.provider_finder import ProviderFinder


SAMPLE_PAYLOAD = {
    "result_count": 2,
    "results": [
        {
            "number": 1234567890,
            "enumeration_type": "NPI-1",
            "basic": {"first_name": "Jane", "last_name": "Doe", "credential": "MD"},
            "taxonomies": [
                {"desc": "Endocrinology, Diabetes & Metabolism", "primary": True, "state": "FL"},
                {"desc": "Internal Medicine", "primary": False, "state": "FL"},
            ],
            "addresses": [
                {"address_purpose": "MAILING", "address_1": "PO Box 1", "city": "MIAMI", "state": "FL", "postal_code": "33101"},
                {"address_purpose": "LOCATION", "address_1": "100 Biscayne Blvd", "address_2": "Suite 200",
                 "city": "MIAMI", "state": "FL", "postal_code": "33132", "telephone_number": "305-555-0100"},
            ],
        },
        {
            "number": 9876543210,
            "enumeration_type": "NPI-2",
            "basic": {"organization_name": "South Florida Sports Medicine Group"},
            "taxonomies": [{"desc": "Sports Medicine", "primary": True, "state": "FL"}],
            "addresses": [
                {"address_purpose": "LOCATION", "address_1": "200 Ocean Dr", "city": "MIRAMAR",
                 "state": "FL", "postal_code": "33025", "telephone_number": "954-555-0199"}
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
    for specialty in ClinicianSpecialty:
        assert specialty in SPECIALTY_TAXONOMY


def test_zip_parse_and_normalize():
    sample = {"places": [{"latitude": "25.7909", "longitude": "-80.1300",
                          "place name": "Miami Beach", "state abbreviation": "FL"}]}
    r = parse_zip(sample)
    assert r["city"] == "Miami Beach" and r["state"] == "FL"
    assert abs(r["lat"] - 25.7909) < 1e-6
    assert parse_zip({"places": []}) is None
    assert zip5("331392710") == "33139"
    assert zip5("33139-2710") == "33139"
    assert zip5("abc") is None


def test_haversine_known_distance():
    # Miami Beach to Fort Lauderdale is roughly 23 miles.
    d = haversine_miles(25.7909, -80.13, 26.1224, -80.1373)
    assert 20 < d < 26


ZIPS = {
    "33140": {"lat": 25.8176, "lng": -80.1260, "city": "Miami Beach", "state": "FL"},
    "33139": {"lat": 25.7909, "lng": -80.1300, "city": "Miami Beach", "state": "FL"},
    "33301": {"lat": 26.1224, "lng": -80.1373, "city": "Fort Lauderdale", "state": "FL"},
    "32202": {"lat": 30.3285, "lng": -81.6612, "city": "Jacksonville", "state": "FL"},
}

RANK_PAYLOAD = {"results": [
    {"number": 1, "basic": {"first_name": "A", "last_name": "Near"},
     "taxonomies": [{"desc": "Endocrinology", "primary": True}],
     "addresses": [{"address_purpose": "LOCATION", "address_1": "1 St", "city": "MIAMI BEACH", "state": "FL", "postal_code": "33139"}]},
    {"number": 2, "basic": {"first_name": "B", "last_name": "Far"},
     "taxonomies": [{"desc": "Endocrinology", "primary": True}],
     "addresses": [{"address_purpose": "LOCATION", "address_1": "2 St", "city": "JACKSONVILLE", "state": "FL", "postal_code": "32202"}]},
    {"number": 3, "basic": {"first_name": "C", "last_name": "Mid"},
     "taxonomies": [{"desc": "Endocrinology", "primary": True}],
     "addresses": [{"address_purpose": "LOCATION", "address_1": "3 St", "city": "FORT LAUDERDALE", "state": "FL", "postal_code": "33301"}]},
]}


class _FakeNppes:
    async def search(self, specialty, state, city=None, limit=20):
        return parse_providers(RANK_PAYLOAD)


class _FakeZip:
    async def lookup(self, z):
        return ZIPS.get(zip5(z))


def test_zip_search_returns_closest_first():
    finder = ProviderFinder(client=_FakeNppes(), zip_geocoder=_FakeZip())
    res = asyncio.run(finder.find(ClinicianSpecialty.ENDOCRINOLOGY, postal_code="33140", limit=2))
    assert res.zip_code == "33140"
    assert res.center_lat is not None
    assert [p.name for p in res.providers] == ["A Near", "C Mid"]   # nearest two, Jacksonville dropped
    assert res.providers[0].distance_miles < res.providers[1].distance_miles
    assert isinstance(res.providers[0], Provider)


def test_state_only_search_has_no_distance():
    finder = ProviderFinder(client=_FakeNppes(), zip_geocoder=_FakeZip())
    res = asyncio.run(finder.find(ClinicianSpecialty.ENDOCRINOLOGY, state="fl", limit=5))
    assert res.center_lat is None
    assert res.count == 3
    assert "not an endorsement" in res.disclaimer
