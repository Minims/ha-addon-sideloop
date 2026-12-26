#!/bin/bash
set -euo pipefail

umask 077
mkdir -p /data/lockdown
rm -f /run/sideloop.sock
python3 -m sideloop &
nginx -g 'daemon off;' &
wait -n
exit 1
