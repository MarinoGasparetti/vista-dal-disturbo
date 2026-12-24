import os
import subprocess
import sys
import time

sys.path.insert(0, os.environ["FLEET_TOOLS"])
import entra  # type: ignore

PY = "FLEET_KEY={0} LD_LIBRARY_PATH={1}/lib {1}/bin/python3 -B".format(os.environ["FLEET_KEY"], os.environ["FLEET_PYTHON"])
LIBERO = "test -z \"$(ls -A /tmp/lavoro 2>/dev/null)\" && awk '{exit !($1 < 1)}' /proc/loadavg && echo LIBERO"
CORPI = sys.argv[1].split(",")
occupati = [ip for ip in CORPI if entra.ssh(LIBERO, ip).stdout.strip() != "LIBERO"]
if occupati:
    sys.exit(f"corpi al lavoro, non tocco niente: {occupati}")
for ip in CORPI:
    entra.ssh("mkdir -p /tmp/lavoro/video", ip)
    for f in os.listdir("/tmp/video"):
        if f.endswith(".py") and f not in ("testa.py", "lancio.py", "albero.py"):
            entra.manda_file(f"/tmp/video/{f}", f"/tmp/lavoro/video/{f}", ip)
testa = subprocess.Popen(f"{PY} testa.py {len(CORPI)}", shell=True, cwd="/tmp/video", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(2)
for ip in CORPI:
    entra.ssh(f"cd /tmp/lavoro/video && {{ nohup env {PY} corpo.py {os.environ['FLEET_HEAD_INSIDE']} 8899 > corpo.log 2>&1 < /dev/null & }}", ip)
time.sleep(3)
for ip in CORPI:
    print(ip, "partito" if entra.ssh("ps -eo args | grep -c '[c]orpo.py'", ip).stdout.strip() == "1" else "NON PARTITO: " + entra.ssh("tail -2 /tmp/lavoro/video/corpo.log", ip).stdout.strip(), flush=True)
for riga in testa.stdout:
    print(riga, end="", flush=True)
testa.wait()
for ip in CORPI:
    print(ip, entra.ssh("rm -rf /tmp/lavoro; echo pulito", ip).stdout.strip(), flush=True)
print("FINE", flush=True)
