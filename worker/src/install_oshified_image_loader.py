"""Install the exact upstream image loader used by the original Oshified graph."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import sys


SOURCE = (
    "https://raw.githubusercontent.com/tsogzark/ComfyUI-load-image-from-url/"
    "66e4c91ffa13ea86be149c0f1a11ad6479bcf0cf/"
)
FILES = {
    "__init__.py": "b776b97767642d9bc1653d3a950225c603a0daa38dfb0c4974689917f62c0c04",
    "nodes/load_image_url_node.py": "3565c7217756b44bfa510016e4abb08424427ef6a07cf21135ccfbf32b30aff7",
}


def verify(data, name, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Legacy Oshified image loader checksum mismatch: {name}")


def install(custom_nodes):
    destination = custom_nodes / "ComfyUI-load-image-from-url"
    if destination.exists():
        for name, expected in FILES.items():
            verify((destination / name).read_bytes(), name, expected)
        return

    with TemporaryDirectory(prefix=".oshified-image-loader-", dir=custom_nodes) as temporary:
        staged = Path(temporary) / "node"
        for name, expected in FILES.items():
            with urlopen(SOURCE + name, timeout=15) as response:
                data = response.read(16_384)
            verify(data, name, expected)
            path = staged / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        staged.rename(destination)


if __name__ == "__main__":
    install(Path(sys.argv[1]))
