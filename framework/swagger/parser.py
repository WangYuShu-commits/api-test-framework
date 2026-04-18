from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml


class OpenApiParser:
    def __init__(self, source: str) -> None:
        self.source = source

    def load(self) -> dict[str, Any]:
        path = Path(self.source)
        if not path.exists():
            raise FileNotFoundError(f"OpenAPI source not found: {self.source}")

        content = path.read_text(encoding="utf-8")
        suffix = path.suffix.lower()
        if suffix in {".yaml", ".yml"}:
            return yaml.safe_load(content)
        return json.loads(content)
