"""Exercise provider selection and status without Anisette, Apple or a device."""
import json
import os
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from sideloop import devices

with tempfile.TemporaryDirectory() as tmp:
    options = Path(tmp) / "options.json"
    check = ("from sideloop.config import ANISETTE; import os; "
             "assert os.environ['ANISETTE_SERVER'] == ANISETTE; print(ANISETTE)")
    for host in (None, "new.ani.sidestore.io", "ani.sidestore.io", "not-allowed.invalid"):
        options.write_text(json.dumps({"anisette_server": host} if host else {}))
        result = subprocess.run([sys.executable, "-c", check], env=dict(os.environ, DATA_DIR=tmp),
                                capture_output=True, text=True, timeout=5)
        if host == "not-allowed.invalid":
            assert result.returncode != 0 and "Unsupported Anisette server" in result.stderr
        else:
            assert result.stdout.strip() == "https://" + (host or "new.ani.sidestore.io"), result.stderr

health = devices.Health()
assert health.snapshot()["anisette"] is None
assert health.snapshot()["muxer"] is None

valid = b'{"client_info":"Example","user_agent":"Test"}'
with patch.object(devices, "ANISETTE", "https://test.invalid/"), \
     patch("urllib.request.urlopen") as get, \
     patch.object(devices, "_mux_reachable", return_value=False), \
     patch.object(devices.store, "device_ids", return_value=[]):
    get.side_effect = TimeoutError
    health.scan()
    get.assert_called_once_with("https://test.invalid/v3/client_info", timeout=10)
    assert health.snapshot()["anisette"] is False
    assert health.snapshot()["muxer"] is False

    get.side_effect = None
    for data in (b"<html>", b"[]", b'{"client_info":"test"}', b'{"client_info":1,"user_agent":"test"}',
                 b'{"client_info":"test","user_agent":" "}', valid + b" " * 4096):
        get.return_value = BytesIO(data)
        get.return_value.status = 200
        assert devices._anisette_up() is False

    get.return_value = BytesIO(valid)
    get.return_value.status = 200
    health.scan()
    assert health.snapshot()["anisette"] is True
    assert get.return_value.closed
