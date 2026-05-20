import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def get_config() -> dict:
    return {
        "input_dir": os.getenv("INPUT_DIR", "samples"),
        "output_dir": os.getenv("OUTPUT_DIR", "output"),
        "rules_file": os.getenv("RULES_FILE", "rules/default.json"),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "fail_threshold": float(os.getenv("FAIL_THRESHOLD", "0.05")),
    }
