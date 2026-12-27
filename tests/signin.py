"""Reproduce the web UI's interactive sign-in with no phone or Apple requests."""
import os
import pty
import subprocess
import tempfile
from pathlib import Path

from sideloop.jobs import Job, run_pty


job = Job("refresh", "Offline 2FA")
job.say("Apple accepted the verification code but still requires two-factor authentication.")
assert not job.needs_input, "a status message must not reopen the code form"


def answer_prompt(data):
    Job.add(job, data)
    if job.needs_input:
        job.send("438107")


job.add = answer_prompt
run_pty(job, ["timeout", "5", "sh", "-ec",
              'echo "Enter two factor code"; read -r code; test "$code" = 438107'])
assert job.rc == 0, "the terminal did not receive the code"
assert "438107" not in str(job.view(0)), "the code was echoed in job details"


with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp)
    app = data / "apps/demo"
    app.mkdir(parents=True)
    (app / "meta.env").write_text("APP_NAME=Demo\nBUNDLE_ID=test.demo\n")
    (app / "app.ipa").touch()
    (data / "config.env").write_text("APPLE_ID=test@example.invalid\nAPPLE_PASSWORD=fake\n")
    for name, body in {
        "idevice_id": "echo phone",
        "ideviceinfo": "exit 0",
        "ideviceprovision": 'touch "$DATA_DIR/probed"; exit 1',
        "AltServer": 'echo "Error: com.rileytestut.AltServer.Localized ($TEST_CODE)." >&2',
    }.items():
        tool = data / name
        tool.write_text("#!/bin/sh\n" + body + "\n")
        tool.chmod(0o700)

    env = dict(os.environ, DATA_DIR=tmp, ALTSERVER_BIN=str(data / "AltServer"),
               PATH=tmp + os.pathsep + os.environ["PATH"])
    cmd = ["refresh.sh", "--app", "demo", "--device", "phone"]
    state = data / "state"
    state.mkdir()
    env["TEST_CODE"] = "-20970"
    master, slave = pty.openpty()
    try:
        run = subprocess.run(cmd + ["--force"], env=env, stdin=slave, stdout=slave,
                             stderr=slave, timeout=10)
        output = os.read(master, 8192).decode()
        assert run.returncode == 1 and "Apple refused the sign-in" in output, output
        assert "-20970" in (state / "refresh.log").read_text()
        assert (state / "signin_failures").read_text().strip() == "1"
    finally:
        os.close(slave)
        os.close(master)
    for code in ("-29004", "-22421"):
        env["TEST_CODE"] = code
        failure = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=10)
        assert failure.returncode == 1, failure
        last_run = (app / "state/phone/last_run").read_text()
        assert code in last_run and "Anisette" in last_run, last_run
    assert (state / "signin_failures").read_text().strip() == "3"
    paused = subprocess.check_output(cmd, env=env, text=True, timeout=10)
    assert "automatic runs are paused" in paused, paused

    # AltServer can report an installation error and still exit zero.
    (data / "AltServer").write_text(
        '#!/bin/sh\necho "Error: com.rileytestut.AltServer.Installation (2)." >&2\n'
    )
    conflict = subprocess.run(cmd + ["--force"], env=env, text=True, capture_output=True, timeout=10)
    assert conflict.returncode == 1, conflict
    last_run = (app / "state/phone/last_run").read_text()
    assert "private key" in last_run and "revoked" in last_run, last_run
    assert (state / "signin_failures").read_text().strip() == "3"
    assert not (data / "probed").exists(), "no device profiles should be probed before signing"
