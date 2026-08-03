import argparse

from app.core.config import get_settings
from app.rag.pipeline import RagPipeline


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--peptide", default="bpc-157")
    args = parser.parse_args()

    response = RagPipeline(get_settings()).answer(args.question, args.peptide)
    print(response.model_dump_json(indent=2))
