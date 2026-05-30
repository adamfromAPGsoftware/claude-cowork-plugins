#!/usr/bin/env python3
"""
Portable path resolution for the APG Sales Plugin.

All scripts import from here instead of hard-coding monorepo paths.
Works in two modes:

  Monorepo mode: plugin lives inside the APG-AI-Operating-System repo.
                 Paths auto-detect from parent directory layout.
  Standalone mode: plugin installed on its own.
                   Paths default to plugin-relative directories.

Explicit overrides in config.yaml → paths: always win over auto-detection.

IMPORTANT: This module must not import any other plugin script module.
Stdlib + PyYAML only.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

# ── Fixed roots ───────────────────────────────────────────────────────────────

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
DATA_DIR    = PLUGIN_ROOT / "data"
CONFIG_PATH = PLUGIN_ROOT / "config.yaml"

# ── Config loader (cached) ────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def load_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    try:
        import yaml  # type: ignore
        return yaml.safe_load(CONFIG_PATH.read_text()) or {}
    except Exception:
        return {}


def _paths_cfg() -> dict:
    return load_config().get("paths") or {}

# ── Environment detection ─────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _detect_monorepo() -> bool:
    """True when the plugin lives inside the APG monorepo."""
    parent = PLUGIN_ROOT.parent
    return (parent / "clients").is_dir() or (parent / "apg-audit-plugin").is_dir()


def _project_root() -> Optional[Path]:
    """Monorepo project root, or None in standalone mode."""
    return PLUGIN_ROOT.parent if _detect_monorepo() else None

# ── Path accessors ────────────────────────────────────────────────────────────

def get_env_path() -> Path:
    """Return the .env file path."""
    override = _paths_cfg().get("env_file", "").strip()
    if override:
        return Path(override).expanduser()
    pr = _project_root()
    if pr and (pr / ".env").exists():
        return pr / ".env"
    plugin_env = PLUGIN_ROOT / ".env"
    if plugin_env.exists():
        return plugin_env
    # Return monorepo location as default even if it doesn't exist yet
    return (pr / ".env") if pr else (PLUGIN_ROOT / ".env")


def get_clients_dir() -> Path:
    """Return the clients/ directory."""
    override = _paths_cfg().get("clients_dir", "").strip()
    if override:
        return Path(override).expanduser()
    pr = _project_root()
    if pr:
        return pr / "clients"
    return PLUGIN_ROOT / "clients"


def get_client_path(slug: str) -> Path:
    return get_clients_dir() / slug


def get_clients_json_path() -> Path:
    return get_clients_dir() / "clients.json"


# Canonical subfolder names -> ordered legacy fallback names.
_SUBFOLDER_ALIASES: dict[str, list[str]] = {
    # ── New canonical names (use these in new code) ──────────────────────────
    "01-materials/meetings":  ["01-meetings", "meetings"],
    "01-materials/documents": ["02-materials", "client-provided-materials"],
    "01-materials/emails":    ["emails", "follow-up-emails", "follow-up"],
    "02-sales":               ["03-sales", "close-page"],
    "03-audit":               [],
    "03-audit/data":          ["audit"],
    "03-audit/deliverables":  ["deliverables"],
    "03-audit/handoff":       ["_handoff"],
    "00-admin":               [],
    "_archive":               [],
    # ── Legacy canonical names (backward compat) ─────────────────────────────
    "01-meetings":  ["01-materials/meetings", "meetings"],
    "02-materials": ["01-materials/documents", "client-provided-materials"],
    "03-sales":     ["02-sales", "close-page"],
    "emails":       ["01-materials/emails", "follow-up-emails", "follow-up"],
    "_handoff":     ["03-audit/handoff"],
}


def get_client_subdir(slug: str, name: str) -> Path:
    """Resolve a client subdirectory by canonical name, falling back to legacy names."""
    client = get_client_path(slug)
    primary = client / name
    if primary.exists():
        return primary
    for fallback in _SUBFOLDER_ALIASES.get(name, []):
        legacy = client / fallback
        if legacy.exists():
            return legacy
    return primary


def get_brand_voice_path() -> Optional[Path]:
    """Return brand-voice.md path, or None if not available.

    Defaults to the copy bundled in this plugin; honours a config override.
    """
    override = _paths_cfg().get("brand_voice", "").strip()
    if override:
        p = Path(override).expanduser()
        return p if p.exists() else None
    candidate = PLUGIN_ROOT / "context" / "brand" / "brand-voice.md"
    return candidate if candidate.exists() else None


def get_social_proof_path() -> Optional[Path]:
    """Return social-proof.yaml path, or None if not available.

    Defaults to the copy bundled in this plugin; honours a config override.
    """
    override = _paths_cfg().get("social_proof", "").strip()
    if override:
        p = Path(override).expanduser()
        return p if p.exists() else None
    candidate = PLUGIN_ROOT / "context" / "brand" / "social-proof.yaml"
    return candidate if candidate.exists() else None


def get_pipeline_config_path() -> Optional[Path]:
    """Return apg-pipeline.md path, or None if not available.

    Defaults to the copy bundled in this plugin; honours a config override.
    """
    override = _paths_cfg().get("pipeline_config", "").strip()
    if override:
        p = Path(override).expanduser()
        return p if p.exists() else None
    candidate = PLUGIN_ROOT / "context" / "pipeline" / "apg-pipeline.md"
    return candidate if candidate.exists() else None


def get_root_scripts_dir() -> Optional[Path]:
    """Return repo-root scripts/ directory, or None in standalone mode."""
    override = _paths_cfg().get("root_scripts_dir", "").strip()
    if override:
        p = Path(override).expanduser()
        return p if p.exists() else None
    pr = _project_root()
    if pr:
        candidate = pr / "scripts"
        if candidate.is_dir():
            return candidate
    return None


def get_root_script(name: str) -> Optional[Path]:
    """Return path to a script in repo-root scripts/, or None."""
    d = get_root_scripts_dir()
    if d:
        p = d / name
        return p if p.exists() else None
    return None


# ── Debug / self-test ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    mode = "monorepo" if _detect_monorepo() else "standalone"
    print(f"Mode:            {mode}")
    print(f"PLUGIN_ROOT:     {PLUGIN_ROOT}  {'exists' if PLUGIN_ROOT.exists() else 'MISSING'}")
    print(f"DATA_DIR:        {DATA_DIR}  {'exists' if DATA_DIR.exists() else 'MISSING'}")
    print(f"CONFIG_PATH:     {CONFIG_PATH}  {'exists' if CONFIG_PATH.exists() else 'MISSING'}")
    print(f".env:            {get_env_path()}  {'exists' if get_env_path().exists() else 'MISSING'}")
    print(f"clients_dir:     {get_clients_dir()}  {'exists' if get_clients_dir().exists() else 'MISSING'}")
    bv = get_brand_voice_path()
    print(f"brand_voice:     {bv if bv else 'not found (optional)'}")
    sp = get_social_proof_path()
    print(f"social_proof:    {sp if sp else 'not found (optional)'}")
    pc = get_pipeline_config_path()
    print(f"pipeline_config: {pc if pc else 'not found (optional)'}")
    rs = get_root_scripts_dir()
    print(f"root_scripts:    {rs if rs else 'not found (optional)'}")
