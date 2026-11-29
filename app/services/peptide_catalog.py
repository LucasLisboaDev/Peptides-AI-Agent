import json
from pathlib import Path

from app.models.domain import PeptideRecord


class PeptideCatalog:
    def __init__(self, data_dir: Path = Path("data/peptides")):
        self.data_dir = data_dir

    def get(self, slug: str) -> PeptideRecord:
        path = self.data_dir / f"{slug}.json"
        if not path.exists():
            raise KeyError(f"Unknown peptide: {slug}")
        return PeptideRecord.model_validate(json.loads(path.read_text()))

    def list_slugs(self) -> list[str]:
        """All peptide slugs with a catalog record, sorted."""
        return sorted(p.stem for p in self.data_dir.glob("*.json"))

    def list_all(self) -> list[PeptideRecord]:
        """Every catalog record, sorted by primary name."""
        records = [self.get(slug) for slug in self.list_slugs()]
        return sorted(records, key=lambda r: r.primary_name.lower())
