#!/usr/bin/env python3
"""Importe les lots SAF generes dans les collections DSpace correspondantes."""
import json
import os
import re
import subprocess
import sys
import unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCKER = os.path.join(BASE, "docker")
IMPORT = os.path.join(BASE, "import")
SAF = os.path.join(IMPORT, "saf")
MAP = os.path.join(IMPORT, "map")
LOGS = os.path.join(IMPORT, "logs")


def slug(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return text[:60]


def main(only=None):
    os.makedirs(MAP, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    structure = json.load(open(os.path.join(BASE, "data", "structure.json"), encoding="utf-8"))
    lookup = {}
    for key, s in structure["structures"].items():
        for cname, coll in s["collections"].items():
            lookup[slug(f"{key}_{cname}")] = coll["handle"]

    lots = sorted(d for d in os.listdir(SAF) if os.path.isdir(os.path.join(SAF, d)))
    failures = []
    for lot in lots:
        if only and only not in lot:
            continue
        handle = lookup.get(lot)
        if not handle:
            print(f"Lot ignore (collection inconnue) : {lot}")
            continue
        mapfile = os.path.join(MAP, f"{lot}.map")
        if os.path.exists(mapfile):
            print(f"= Lot deja importe (mapfile present) : {lot}")
            continue
        cmd = [
            "docker", "compose", "-p", "esi", "-f", "cli.yml", "run", "--rm", "dspace-cli",
            "import", "-a",
            "-s", f"/import/saf/{lot}",
            "-c", handle,
            "-e", "admin@esi.ac.ma",
            "-m", f"/import/map/{lot}.map",
        ]
        print(f"+ Import {lot} -> collection {handle}")
        proc = subprocess.run(cmd, cwd=DOCKER, capture_output=True, text=True)
        log_path = os.path.join(LOGS, f"{lot}.log")
        with open(log_path, "w", encoding="utf-8") as fh:
            fh.write(proc.stdout)
            fh.write(proc.stderr)
        ok = proc.returncode == 0 and "The script has completed" in (proc.stdout + proc.stderr)
        if not ok:
            failures.append(lot)
            tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-12:])
            print(f"  ! ECHEC {lot} (voir {log_path})\n{tail}")
        else:
            print(f"  OK  {lot}")

    if failures:
        print("Lots en echec :", failures)
        return 1
    print("Tous les lots ont ete importes.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
