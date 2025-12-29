#!/usr/bin/env python3
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Use 0.0.0.0 so your phone can reach it over LAN
    app.run(host="0.0.0.0", port=8000, debug=False, threaded=True)
