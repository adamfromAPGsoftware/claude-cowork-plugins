"""
_config.py — Shared config loader for Marketing Plugin scripts.

All scripts import load_config() from here to read config.yaml.
The config file is located at the plugin root (one level above scripts/).

Usage:
    from _config import load_config
    config = load_config()
    domain = config["domains"]["base"]
    pages_project = config["cloudflare"]["pages_project"]
"""

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: 'pyyaml' not installed. Run: pip install pyyaml", file=sys.stderr)
    sys.exit(1)


PLUGIN_ROOT = Path(__file__).parent.parent
CONFIG_PATH = PLUGIN_ROOT / "config.yaml"


def load_config() -> dict:
    """Load and return config.yaml from the plugin root."""
    if not CONFIG_PATH.exists():
        print(
            f"Error: config.yaml not found at {CONFIG_PATH}\n"
            "Run /marketing:setup in Claude Code to configure the plugin.",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)

    if not config:
        print(
            "Error: config.yaml is empty. Run /marketing:setup to configure the plugin.",
            file=sys.stderr,
        )
        sys.exit(1)

    return config
