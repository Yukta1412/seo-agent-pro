"""JSON output for crawler results."""

import json
from pathlib import Path
from typing import Iterable

from .models import PageData


# Write collected records in a portable, human-readable JSON file.
def write_crawl_json(pages: Iterable[PageData], output_path: str | Path) -> Path:
    """Save page records to JSON and return the resolved output path."""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = {"pages": [page.to_dict() for page in pages]}
    destination.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return destination