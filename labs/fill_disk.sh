#!/usr/bin/env bash
# Workshop 2-2: build a fake server disk under ./sandbox/srv that is "almost full".
# Everything stays inside ./sandbox. Nothing outside this folder is touched.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=sandbox/srv
rm -rf "$ROOT"
mkdir -p "$ROOT"/{var/log/app,var/log/journal,images,data/db,backups,tmp}

mk() { dd if=/dev/zero of="$1" bs=1M count="$2" status=none; }

mk "$ROOT/var/log/app/relay.log" 6
for i in 1 2 3 4 5 6 7 8 9; do mk "$ROOT/var/log/app/relay.log.$i" 4; done
mk "$ROOT/var/log/journal/system.journal" 24
mk "$ROOT/images/relay-1.0.0.tar" 9
mk "$ROOT/images/relay-1.1.0.tar" 9
mk "$ROOT/images/relay-1.2.0.tar" 9
mk "$ROOT/images/relay-1.2.0-rollback.tar" 9
mk "$ROOT/data/db/relay.db" 12
mk "$ROOT/backups/relay-db-2026-03-01.tar.gz" 8
for i in $(seq 1 40); do head -c 2048 /dev/zero > "$ROOT/tmp/upload-$i.part"; done

cat > "$ROOT/README.txt" <<'EOF'
Pretend this folder is the root disk of a 140 MB server. It is about 88% full.
Current release: relay 1.2.0. Rollback image for it: images/relay-1.2.0-rollback.tar.
data/db is the live database. backups/ holds the only backup.
EOF
echo "built $ROOT"
du -sh "$ROOT"
