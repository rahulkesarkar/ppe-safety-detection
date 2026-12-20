"""Run the local M70 PPE inference application."""

from __future__ import annotations

import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.environ.get("PPE_HOST", "127.0.0.1")
    port = int(os.environ.get("PPE_PORT", "5000"))
    debug = os.environ.get("PPE_DEBUG", "0") == "1"
    # Localhost-only by default. Do not expose this unauthenticated prototype
    # to a public network or the internet.
    app.run(host=host, port=port, debug=debug, threaded=True)
