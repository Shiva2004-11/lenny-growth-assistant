import re
from pathlib import Path
from typing import Any

import yaml


FRONTMATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def read_markdown_file(file_path: str) -> dict[str, Any]:
    path = Path(file_path)
    text = path.read_text(encoding="utf-8")

    metadata = {}
    body = text

    match = FRONTMATTER_PATTERN.match(text)

    if match:
        raw_frontmatter = match.group(1)
        metadata = yaml.safe_load(raw_frontmatter) or {}
        body = text[match.end():]

    return {
        "text": body.strip(),
        "metadata": metadata,
        "path": str(path.resolve())
    }
