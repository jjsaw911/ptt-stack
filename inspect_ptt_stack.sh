#!/usr/bin/env bash
set -e

echo "== [1] Docker: running containers (all) =="
sudo docker ps || true
echo

echo "== [2] Docker Compose: services in this stack =="
if command -v docker compose >/dev/null 2>&1; then
  sudo docker compose ps || true
elif command -v docker-compose >/dev/null 2>&1; then
  sudo docker-compose ps || true
else
  echo "  docker compose / docker-compose not found"
fi
echo

echo "== [3] Docker Compose: full resolved config =="
if command -v docker compose >/dev/null 2>&1; then
  sudo docker compose config || true
elif command -v docker-compose >/dev/null 2>&1; then
  sudo docker-compose config || true
fi
echo

echo "== [4] LiveKit config files under ./livekit =="
if [ -d livekit ]; then
  find livekit -maxdepth 5 -type f \( -iname "livekit*.yml" -o -iname "livekit*.yaml" \) 2>/dev/null | sed 's/^/  /' || true
else
  echo "  (no livekit directory)"
fi
echo

echo "== [5] NGINX config files under ./nginx =="
if [ -d nginx ]; then
  find nginx -maxdepth 5 -type f \( -name "*.conf" -o -name "nginx.conf" \) 2>/dev/null | sed 's/^/  /' || true
else
  echo "  (no nginx directory)"
fi
echo

echo "== [6] NGINX: search for /token, /rtc, and ptt.docuwhisper.com =="
if [ -d nginx ]; then
  echo "-- /token --"
  grep -R "/token" nginx -n || echo "  (no /token found)"
  echo
  echo "-- /rtc --"
  grep -R "/rtc" nginx -n || echo "  (no /rtc found)"
  echo
  echo "-- ptt.docuwhisper.com --"
  grep -R "ptt.docuwhisper.com" nginx -n || echo "  (no ptt.docuwhisper.com found)"
else
  echo "  (no nginx directory to search)"
fi
echo

echo "== [7] Backend folder contents =="
if [ -d backend ]; then
  ls -R backend | sed 's/^/  /'
else
  echo "  (no backend directory)"
fi
echo

echo "== Done. =="
