"""Shared client for the Gradio servers running on Colab."""
from __future__ import annotations

import os
import sys
import time


def client(env_var: str, url: str | None, notebook: str):
    url = url or os.environ.get(env_var)
    if not url:
        sys.exit(f"No server link. Run colab/{notebook} in Colab and put {env_var}=... in .env (or pass --url).")
    try:
        from gradio_client import Client
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    try:
        return Client(url, verbose=False)
    except Exception as e:
        sys.exit(f"Can't reach {url}: {e}\nIs the Colab tab still running? The link changes every session.")


def call(c, *args, api_name: str, retries: int = 2):
    for attempt in range(1, retries + 1):
        try:
            return c.predict(*args, api_name=api_name)
        except Exception as e:
            if attempt == retries:
                sys.exit(f"{api_name} failed: {e}")
            print(f"   retry {attempt} ({e})")
            time.sleep(5)
