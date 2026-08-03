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
