import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from chutes_proxy.app import app  # noqa: E402


__all__ = ["app"]


# Compatibility entrypoint:
# uvicorn proxy:app --host 0.0.0.0 --port 8001
# Preferred module entrypoint:
# uvicorn chutes_proxy.app:app --app-dir src --host 0.0.0.0 --port 8001
