import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SEED = 42

# Pinned commit of https://github.com/ParticleMedia/RAGTruth (MIT licence)
RAGTRUTH_COMMIT = "c103204b9ce28d6bbad859304bf30de72b8ed8fe"
RAGTRUTH_URL = f"https://raw.githubusercontent.com/ParticleMedia/RAGTruth/{RAGTRUTH_COMMIT}"

SIM_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
NLI_MODEL = "cross-encoder/nli-deberta-v3-xsmall"
BASE_MODEL = "distilroberta-base"

MAX_LENGTH = 512      # tokens per (evidence, sentence) pair
WINDOW_WORDS = 120    # source window size
STRIDE_WORDS = 90     # windows overlap by 30 words
TOP_WINDOWS = 2       # windows kept as evidence for each sentence
MAX_SENTENCES = 40    # answer sentences checked


def artifacts_dir(quick: bool = False) -> Path:
    default = ROOT / ("artifacts-quick" if quick else "artifacts")
    return Path(os.getenv("ARTIFACTS_DIR", default))


def db_path() -> Path:
    return Path(os.getenv("DB_PATH", ROOT / "db" / "checks.db"))
