#!/usr/bin/env bash
# Pre-session check. Run it a day ahead so licence / network problems surface early.
set -u
ok()   { printf '  [ok]   %s\n' "$1"; }
bad()  { printf '  [FAIL] %s\n' "$1"; FAILED=1; }
note() { printf '  [info] %s\n' "$1"; }
FAILED=0

echo "Core tools"
if command -v python3 >/dev/null && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'; then
  ok "python3 $(python3 --version 2>&1 | cut -d' ' -f2) (>= 3.10)"
else bad "python3 >= 3.10 required"; fi
command -v git >/dev/null && ok "git $(git --version | cut -d' ' -f3)" || bad "git not found"
command -v make >/dev/null && ok "make" || bad "make not found (see README for the raw pytest commands)"

echo "Codex"
if command -v codex >/dev/null; then ok "codex CLI: $(codex --version 2>&1 | head -1)"; else bad "codex CLI not found (npm i -g @openai/codex  or  brew install codex)"; fi
note "Run 'codex' once and sign in before the session."

echo "Network"
for url in https://pypi.org https://registry.npmjs.org; do
  if command -v curl >/dev/null && curl -fsS -m 8 -o /dev/null "$url"; then ok "reach $url"; else bad "cannot reach $url (proxy / allowlist?)"; fi
done
note "Also confirm with IT that your agent's own API endpoints are reachable; sign in once before the session."

echo
[ "$FAILED" = 0 ] && echo "Preflight passed." || { echo "Preflight found problems (see above)."; exit 1; }
