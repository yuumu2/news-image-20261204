"""Copy the verified poster to the competition output directory."""

import os
from pathlib import Path


def main():
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    poster = Path(__file__).resolve().with_name("entry_image.jpg")
    (output_dir / "entry.png").write_bytes(poster.read_bytes())


if __name__ == "__main__":
    main()
