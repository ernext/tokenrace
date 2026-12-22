#!/usr/bin/env python3
"""Ricostruisce integralmente index.json a partire dai file in runs/.

Lo esegue la CI del repository dati a ogni push su main (workflow index.yml).
Rigenerazione completa e non incrementale: un commit d'indice perso si autoguarisce
alla run successiva. Solo libreria standard.

Ogni riga dell'indice è un run appiattito: metadati dell'invio + blocco macchina +
campi del run, più il link di provenienza (file al commit).
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^(.+)-(\d{8}-\d{6})\.json$")
MACHINE_KEYS = ("hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated")


def main() -> int:
    repo = os.environ.get("GITHUB_REPOSITORY", "ernext/tokenrace")
    sha = os.environ.get("GITHUB_SHA", "main")
    rows = []
    for path in sorted((ROOT / "runs").rglob("*.json")):
        with open(path, encoding="utf-8") as f:
            sub = json.load(f)
        m = NAME_RE.match(path.name)
        handle = m.group(1) if m else path.stem
        rel = path.relative_to(ROOT).as_posix()
        # il percorso pubblico è sotto registry/ nella repo principale
        source = f"https://github.com/{repo}/blob/{sha}/registry/{rel}"
        machine = {k: sub["machine"].get(k) for k in MACHINE_KEYS}
        for run in sub["runs"]:
            rows.append({"file": rel, "source": source, "handle": handle,
                         "submitted_at": sub["submitted_at"],
                         "app_version": sub["app_version"], **machine, **run})
    rows.sort(key=lambda r: (r["submitted_at"], r["file"]))
    index = {"schema_version": 1,
             "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             "runs": rows}
    (ROOT / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8")
    print(f"index.json: {len(rows)} run da {len({r['file'] for r in rows})} file")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
