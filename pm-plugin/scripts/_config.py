"""
Shared config loader for PM Plugin scripts.
All scripts import load_config() from here.
"""

import yaml
import os
from pathlib import Path


def find_plugin_root() -> Path:
    """Walk up from this script to find pm-plugin/ root."""
    here = Path(__file__).resolve().parent
    # scripts/ is one level below pm-plugin/
    return here.parent


def load_config() -> dict:
    """Load config.yaml from pm-plugin root. Returns parsed dict."""
    plugin_root = find_plugin_root()
    config_path = plugin_root / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(
            f"config.yaml not found at {config_path}. Run /pm:setup to configure the plugin."
        )
    with open(config_path) as f:
        return yaml.safe_load(f)


def get_brand_tokens(config: dict) -> dict:
    """Extract brand color tokens from config for use in HTML/CSS generation."""
    brand = config.get("brand", {})
    colors = brand.get("colors", {})
    company = config.get("company", {})
    return {
        "COMPANY_NAME": company.get("name", "{YOUR_COMPANY}"),
        "COMPANY_LOGO_URL": company.get("logo_url", ""),
        "COMPANY_ADDRESS": company.get("address", ""),
        "COMPANY_EMAIL": company.get("email", ""),
        "COMPANY_WEBSITE": company.get("website", ""),
        "COLOR_PRIMARY": colors.get("primary", "#1B2A4A"),
        "COLOR_ACCENT": colors.get("accent", "#3B82F6"),
        "COLOR_HIGHLIGHT": colors.get("highlight", "#7DFF00"),
        "COLOR_BG": colors.get("bg", "#0F1923"),
        "COLOR_SURFACE": colors.get("surface", "#162231"),
        "BRAND_TONE": brand.get("tone", "professional and direct"),
    }


def get_pricing_config(config: dict) -> dict:
    """Extract pricing/tax config for proposal generation."""
    pricing = config.get("pricing", {})
    return {
        "currency": pricing.get("currency", "AUD"),
        "currency_symbol": pricing.get("currency_symbol", "$"),
        "tax_label": pricing.get("tax_label", "Tax"),
        "tax_percentage": pricing.get("tax_percentage", 0),
        "default_deposit_percentage": pricing.get("default_deposit_percentage", 50),
        "rd_offset_percentage": pricing.get("rd_offset_percentage", 0),
        "default_hourly_rate": pricing.get("default_hourly_rate", 150),
    }


def get_client_dir(config: dict, client_slug: str) -> Path:
    """Return the data/clients/{slug}/ path for a given client."""
    plugin_root = find_plugin_root()
    return plugin_root / "data" / "clients" / client_slug


def get_project_dir(config: dict, client_slug: str, project_slug: str) -> Path:
    """Return the data/clients/{slug}/{project}/ path for a given project."""
    return get_client_dir(config, client_slug) / project_slug
