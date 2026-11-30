#!/usr/bin/env bash
# Workshop 2-4: build a small git repo where a (fake) token was committed and later "removed".
# The token is a lab value and does not open anything.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=sandbox/leaky-repo
rm -rf "$REPO"
mkdir -p "$REPO"
cd "$REPO"
git init -q
git config user.name "Lab User"
git config user.email "lab@example.com"

cat > app.py <<'EOF'
import os

TOKEN = os.environ["PARTNER_API_TOKEN"]
EOF
echo "# partner sync" > README.md
git add . && git commit -q -m "Add partner sync skeleton"

mkdir -p config
cat > config/settings.env <<'EOF'
PARTNER_API_URL=https://api.example.com
PARTNER_API_TOKEN=lab_fake_6b1f0c2e9a7d4433
EOF
git add . && git commit -q -m "Add settings for local testing"

echo "print('sync ok')" >> app.py
git add . && git commit -q -m "Log a line after sync"

git rm -q config/settings.env
echo "config/*.env" > .gitignore
git add . && git commit -q -m "Remove settings file"

echo "built $REPO with $(git rev-list --count HEAD) commits"
