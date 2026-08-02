from pathlib import Path
from typing import Iterator

from app.loaders.markdown_loader import read_markdown_file


def load_transcripts(base_path: str) -> Iterator[dict]:
    base_dir = Path(base_path)

    for episode_dir in sorted(base_dir.iterdir()):
        if not episode_dir.is_dir():
            continue

        transcript_path = episode_dir / "transcript.md"

        if not transcript_path.exists():
            continue

        document = read_markdown_file(str(transcript_path))
        metadata = document["metadata"]

        yield {
            "text": document["text"],
            "metadata": {
                "source": metadata.get("title") or episode_dir.name,
                "page": 1,
                "document_type": "episode",
                "episode": episode_dir.name
            },
        }
