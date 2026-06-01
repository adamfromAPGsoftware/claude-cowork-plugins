# Verify API Credentials [VA]

Check all credentials and MCP connections live. Guide the user through fixing any failures interactively.

---

## Step 1 — Run All Checks

Work through each service below in order. Use **MCP tool calls** for Meta and Higgsfield — no script needed. Use **Bash** for Cloudflare, Apify, and GA4.

**Icons:** `✓` pass · `⚠` warning · `✗` fail · `○` skipped (optional, not configured)

---

## Required — Meta Ads MCP

Call the Meta MCP health check:
```
Call Meta MCP → health_check
```

- `✓ Connected` — auth is valid, ad accounts are accessible
- `✗ Not connected` — user needs to complete OAuth at `https://mcp.facebook.com/ads`

If connected, also call:
```
Call Meta MCP → get_ad_accounts
```
Confirm at least one ad account is returned. Report the account ID(s) found.

---

## Required — Cloudflare

Check both env vars and test the token:

```bash
python3 - <<'EOF'
import os, sys
from pathlib import Path

# Load .env
for p in [Path("marketing-plugin/.env"), Path(".env")]:
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        break

token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")

if not token or not account_id:
    print(f"FAIL: missing {'CLOUDFLARE_API_TOKEN' if not token else 'CLOUDFLARE_ACCOUNT_ID'}")
    sys.exit(1)

import urllib.request, json
req = urllib.request.Request(
    f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects?per_page=1",
    headers={"Authorization": f"Bearer {token}"}
)
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read())
        if data.get("success"):
            print(f"OK: token valid, account {account_id} accessible")
        else:
            print(f"FAIL: {data.get('errors', [])}")
            sys.exit(1)
except Exception as e:
    print(f"FAIL: {e}")
    sys.exit(1)
EOF
```

---

## Optional — Higgsfield MCP

Call the Higgsfield MCP list_models:
```
Call Higgsfield MCP → list_models (or any lightweight read)
```

- `✓ Connected` — image/video generation is available
- `○ Not connected` — add `higgsfield` MCP to Claude Code settings and connect via OAuth. All image/video generation will be unavailable until this is set up.

---

## Optional — fal-ai MCP

fal-ai MCP is platform-level — it is always available as `mcp__fal-ai__*` tools. No key or config needed.

Report: `✓ Platform-level MCP — always available (music generation, image tools)`

---

## Optional — Apify (competitor scraping)

```bash
python3 - <<'EOF'
import os, sys
from pathlib import Path

for p in [Path("marketing-plugin/.env"), Path(".env")]:
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        break

key = os.environ.get("APIFY_API_TOKEN", "")
if not key:
    print("SKIP: APIFY_API_TOKEN not set (optional — competitor scraping unavailable)")
    sys.exit(0)

import urllib.request, json
req = urllib.request.Request(
    "https://api.apify.com/v2/users/me",
    headers={"Authorization": f"Bearer {key}"}
)
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read())
        print(f"OK: {data.get('data', {}).get('username', 'authenticated')}")
except Exception as e:
    print(f"FAIL: {e}")
    sys.exit(1)
EOF
```

---

## Optional — GA4

```bash
python3 - <<'EOF'
import os, sys
from pathlib import Path

for p in [Path("marketing-plugin/.env"), Path(".env")]:
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        break

creds = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "ga4-service-account.json")
key_path = Path("marketing-plugin") / creds
if not key_path.exists():
    key_path = Path(creds)

if not key_path.exists():
    print("SKIP: ga4-service-account.json not found (optional — GA4 tracking unavailable)")
    sys.exit(0)

import json
data = json.loads(key_path.read_text())
print(f"OK: service account key found — {data.get('client_email', 'email unknown')}")
print("     Note: GA4 property access is only verified when fetch-ga4-analytics.py runs.")
EOF
```

---

## Optional — Anthropic API (competitor creative analysis)

```bash
python3 - <<'EOF'
import os, sys
from pathlib import Path

for p in [Path("marketing-plugin/.env"), Path(".env")]:
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        break

key = os.environ.get("ANTHROPIC_API_KEY", "")
if not key:
    print("SKIP: ANTHROPIC_API_KEY not set (optional — competitor creative analysis unavailable)")
    sys.exit(0)

import urllib.request, json
req = urllib.request.Request(
    "https://api.anthropic.com/v1/models",
    headers={"x-api-key": key, "anthropic-version": "2023-06-01"}
)
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        print("OK: Anthropic API key valid")
except Exception as e:
    print(f"FAIL: {e}")
    sys.exit(1)
EOF
```

---

## Optional — fal.ai Direct (video transcription)

```bash
python3 - <<'EOF'
import os, sys
from pathlib import Path

for p in [Path("marketing-plugin/.env"), Path(".env")]:
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())
        break

key = os.environ.get("FAL_API_KEY", "")
if not key:
    print("SKIP: FAL_API_KEY not set (optional — transcribe-ugc.py unavailable)")
    print("      AI-generated UGC uses scenes.json for captions — no transcription needed.")
    sys.exit(0)

import urllib.request, json
req = urllib.request.Request(
    "https://fal.ai/api/auth/check",
    headers={"Authorization": f"Key {key}"}
)
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        print("OK: fal.ai API key valid")
except Exception as e:
    code = getattr(e, "code", None)
    if code == 401:
        print("FAIL: fal.ai key is invalid or revoked")
        sys.exit(1)
    print(f"WARN: could not verify key ({e}) — may still be valid")
EOF
```

---

## Step 2 — Show Summary and Handle Failures

After running all checks, display:

```
REQUIRED
  ✓ Meta Ads MCP    Connected — act_{id}
  ✓ Cloudflare      Token valid — account {id}

OPTIONAL
  ✓ Higgsfield MCP  Connected
  ✓ fal-ai MCP      Platform-level (always available)
  ○ Apify           Not set (competitor scraping unavailable)
  ✓ GA4             Key found — {client_email}
  ○ Anthropic API   Not set (competitor analysis unavailable)
  ○ fal.ai Direct   Not set (transcription unavailable)
```

---

## Fix Flows — Required

### Meta Ads MCP — not connected

```
Your Meta Ads MCP isn't connected yet.

  1. Add this to your Claude Code MCP settings (~/.claude/settings.json):
       "meta-ads": { "url": "https://mcp.facebook.com/ads" }
  2. Restart Claude Code
  3. Ask me to run a Meta MCP health_check — you'll be prompted to log in via OAuth
  4. Log in with your Meta Business account and grant ads_management + ads_read permissions

No tokens to manage — Meta MCP handles auth automatically.

Type 'retry' when done.
```

### Cloudflare — token or account ID missing/invalid

**Missing credentials:**
```
  1. Account ID: dash.cloudflare.com → Workers & Pages → Account ID (right sidebar)
  2. API Token: dash.cloudflare.com → Profile → API Tokens → Create Custom Token
     Permissions (all Account scope):
       Cloudflare Pages → Edit
       Workers Scripts → Edit
       Workers R2 Storage → Edit
  3. Add both to .env:
       CLOUDFLARE_API_TOKEN=...
       CLOUDFLARE_ACCOUNT_ID=...

Type 'retry' when done.
```

**Token invalid or permission denied:**
```
  1. Go to dash.cloudflare.com → Profile → API Tokens
  2. Find or recreate the Marketing Plugin token
  3. Verify it has: Pages Edit, Workers Scripts Edit, Workers R2 Edit
  4. Update CLOUDFLARE_API_TOKEN in .env

Type 'retry' when done.
```

---

## Fix Flows — Optional

For optional failures, offer the choice first:
```
{service} isn't set up — but it's optional and won't block the rest of setup.

Want to fix it now? ('fix' / 'skip')
```

### Higgsfield MCP — not connected
```
  1. Add to Claude Code MCP settings:
       "higgsfield": { "url": "https://mcp.higgsfield.ai" }
  2. Restart Claude Code and connect via OAuth
  3. Add credits at higgsfield.ai if needed

Type 'retry' or 'skip'.
```

### Apify — invalid token
```
  1. Go to console.apify.com/account/integrations
  2. Copy your Personal API Token
  3. Update APIFY_API_TOKEN in .env

Type 'retry' or 'skip'.
```

### GA4 — key file missing
```
  1. console.cloud.google.com → IAM & Admin → Service Accounts
  2. Click your account → Keys → Add Key → JSON → download
  3. Rename to ga4-service-account.json
  4. Move it into marketing-plugin/

Type 'retry' or 'skip'.
```

### Anthropic API — key missing
```
  1. console.anthropic.com/settings/keys → Create key
  2. Add to .env:  ANTHROPIC_API_KEY=sk-ant-...
  Note: if Claude Code is already configured, run: echo $ANTHROPIC_API_KEY

Type 'retry' or 'skip'.
```

### fal.ai Direct — key missing
```
  1. fal.ai/dashboard/keys → Create key
  2. Add to .env:  FAL_API_KEY=...
  Note: only needed for transcribe-ugc.py on real filmed footage.
        AI-generated UGC via Higgsfield uses scenes.json for captions.

Type 'retry' or 'skip'.
```

---

## After Required Checks Pass

```
✅ All required credentials verified — you're good to go.

{list optional skips/warnings if any}

Moving on to Section 1 — Company Identity...
```
