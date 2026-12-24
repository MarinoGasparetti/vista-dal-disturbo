import os
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
SSH = ["sshpass", "-p", os.environ["FLEET_PASSWORD"], "ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "root@" + os.environ["FLEET_HEAD"]]
CORPI = os.environ["FLEET_BODIES"]
PY = os.environ["FLEET_PYTHON"]
AMBIENTE = " ".join(f"{k}={os.environ[k]}" for k in ("FLEET_KEY", "FLEET_PYTHON", "FLEET_TOOLS", "FLEET_HEAD_INSIDE"))


def testa(comando: str, dati: bytes = b"") -> str:
    return subprocess.run(SSH + [comando], input=dati, capture_output=True).stdout.decode()


if sys.argv[1] == "avvia":
    quanti = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    acceso = testa("ps -eo args | grep -c '[l]ancio.py'").strip()
    if acceso != "0":
        sys.exit("la testa non risponde" if not acceso else "il video gira già")
    testa("rm -rf /tmp/video && mkdir -p /tmp/video")
    for nome in ("testa.py", "albero.py", "lancio.py", "corpo.py", "rete.py", "scheda.py", "programmi.py"):
        testa(f"cat > /tmp/video/{nome}", (QUI / nome).read_bytes())
    corpi = ",".join(CORPI.split(",")[:quanti])
    testa(f"cd /tmp/video && {{ nohup env {AMBIENTE} LD_LIBRARY_PATH={PY}/lib {PY}/bin/python3 -B lancio.py {corpi} > giro.log 2>&1 < /dev/null & }}")
    print(f"avviata la vista su {quanti} corpi; guarda con: avvia.py stato")
elif sys.argv[1] == "ferma":
    print(testa("kill $(ps -eo pid,args | grep '[t]esta.py' | awk '{print $1}') && echo 'testa fermata: i corpi si chiudono e si puliscono'"))
else:
    print(testa("tail -20 /tmp/video/giro.log"))
