#!/bin/bash
set -euo pipefail

image=${1:?Pass the built ARM64 image}
docker run --rm --network none -i --entrypoint python3 "$image" - < "$(dirname "$0")/health.py"
net=$(docker network create --internal --subnet 172.30.32.0/23 "sideloop-test-$$")
data=$(docker volume create)
app="sideloop-test-$$"
cleanup() {
    docker logs "$app" || true
    docker rm -f "$app" || true
    docker volume rm "$data"
    docker network rm "$net"
}
trap cleanup EXIT

start() {
    docker run -d --init --network "$net" --ip 172.30.32.3 --name "$app" -v "$data:/data" "$image"
    for _ in {1..30}; do
        if docker exec "$app" test -S /run/sideloop.sock; then
            break
        fi
        sleep 1
    done
    test "$(docker exec "$app" curl -s -w '%{http_code}' -o /dev/null http://127.0.0.1:19871/)" = 403
}

# Use Supervisor's address on an isolated network.
ingress() {
    docker run --rm -i --network "$net" --ip 172.30.32.2 --entrypoint bash "$image" -eu
}

start
docker exec "$app" touch /var/lib/lockdown/test-pairing
docker exec "$app" sh -ec '
    test "$XDG_CONFIG_HOME" = /data/.config/sideloop-v2
    test "$ALTSERVER_ANISETTE_PROTOCOL" = v3
    mkdir -p /data/.config/AltServer/anisette-v3 "$XDG_CONFIG_HOME/AltServer/anisette-v3"
    echo old > /data/.config/AltServer/anisette-v3/test
    echo new > "$XDG_CONFIG_HOME/AltServer/anisette-v3/test"
    echo 3 > /data/state/signin_failures
'
ingress <<'CHECK'
url=http://172.30.32.3:19871
curl -fsS "$url/api/health"
curl -fsS "$url/" -o /tmp/ui
grep -Fq 'fetch("." + path, o)' /tmp/ui
grep -Fq 'x.open("POST", "./api/ipa")' /tmp/ui
test "$(curl -s -w '%{http_code}' -o /dev/null "$url/api/state")" = 401
curl -fsS -D /tmp/headers -H 'X-Ingress-Path: /api/hassio_ingress/test' \
    -H 'X-Requested-With: sideloop' -H 'Transfer-Encoding: chunked' \
    -d '{"password":"test-password"}' "$url/api/auth/setup"
grep -Fiq 'Path=/api/hassio_ingress/test/' /tmp/headers
cookie=$(sed -n 's/^Set-Cookie: \([^;]*\);.*/\1/ip' /tmp/headers)
python3 - <<'PY'
import plistlib, zipfile
with zipfile.ZipFile('/tmp/test.ipa', 'w') as archive:
    archive.writestr('Payload/Example.app/Info.plist', plistlib.dumps({'CFBundleIdentifier':'test.example'}))
    archive.writestr('Payload/Example.app/data', bytes(2**21))
PY
curl -fsS -b "$cookie" -H 'X-Requested-With: sideloop' -H 'Transfer-Encoding: chunked' \
    --data-binary @/tmp/test.ipa "$url/api/ipa" | grep -q 'test.example'
CHECK

docker rm -f "$app"
start
docker exec "$app" test -f /data/lockdown/test-pairing
docker exec "$app" sh -ec '
    grep -qx old /data/.config/AltServer/anisette-v3/test
    grep -qx new "$XDG_CONFIG_HOME/AltServer/anisette-v3/test"
    grep -qx 3 /data/state/signin_failures
'
ingress <<'CHECK'
curl -fsS http://172.30.32.3:19871/api/auth | grep -q '"has_password": true'
CHECK
