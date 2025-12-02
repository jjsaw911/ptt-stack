#!/usr/bin/env bash
set -e

echo "== docker compose ps =="
if command -v docker compose >/dev/null 2>&1; then
  sudo docker compose ps
elif command -v docker-compose >/dev/null 2>&1; then
  sudo docker-compose ps
fi

echo
echo "== docker ps (all) =="
sudo docker ps

echo
echo "== Logs for ptt-livekit (container) =="
sudo docker logs --tail=100 ptt-livekit || echo "  (no ptt-livekit container logs yet)"

echo
echo "== Logs for livekit service via compose (if available) =="
if command -v docker compose >/dev/null 2>&1; then
  sudo docker compose logs livekit --tail=100 || true
elif command -v docker-compose >/dev/null 2>&1; then
  sudo docker-compose logs livekit --tail=100 || true
fi
