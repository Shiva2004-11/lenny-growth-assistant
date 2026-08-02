from pathlib import Path
from typing import Iterator

from app.loaders.markdown_loader import read_markdown_file


def load_index_documents(base_path: str) -> Iterator[dict]:
    base_dir = Path(base_path)

    for markdown_file in sorted(base_dir.glob("*.md")):
        document = read_markdown_file(str(markdown_file))

        yield {
            "text": document["text"],
            "metadata": {
                "source": markdown_file.name,
                "page": 1,
                "document_type": "topic",
                "episode": None
            },
        }
