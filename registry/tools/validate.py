#!/usr/bin/env python3
"""Valida i file di submission del registro (solo libreria standard).

Regole allineate a schema.json: se cambi una, cambia anche l'altra.
La validazione è severa di proposito: i bounds fermano il pasticcione (NaN,
JSON troncato, numeri impossibili), la provenienza resta umana (link al commit).

Uso:
    python tools/validate.py              # tutti i file in runs/
    python tools/validate.py file1.json … # solo i file indicati

Esce 1 alla prima lista di errori stampata, 0 se tutto è valido.
"""

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TOP_KEYS = {"schema_version", "submitted_at", "app_version", "machine", "runs"}
MACHINE_KEYS = {"hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated"}
RUN_KEYS = {
    "ts", "server", "model", "prompt_type", "prompt_lang", "run", "cold",
    "temperature", "seed", "max_tokens", "repetitions", "no_reasoning",
    "no_reasoning_fields", "ttft", "tok_s_gen", "tok_s_eff", "total",
    "tok_in", "tok_out", "tok_reason", "tok_answer", "prompt_tok_s",
    "ram_before", "ram_peak", "estimated", "split_estimated", "ttft_answer",
    "tok_s_visible", "reasoning_ratio", "prompt_hash", "prompt_hash_content",
    "prompt_hash_params", "hash_version",
}
# Campi che l'app può lasciare null (il server non li fornisce)
NULLABLE = {"tok_s_gen", "tok_s_eff", "prompt_tok_s", "ttft_answer", "tok_s_visible",
            "reasoning_ratio"}
# Intervalli di sanità: fuori da questi il numero è un errore, non una misura
RANGES = {
    "temperature": (0, 2), "max_tokens": (1, 1_000_000), "repetitions": (1, 50),
    "run": (1, 500), "ttft": (0, 3600), "total": (0, 7200),
    "tok_s_gen": (0, 1_000_000), "tok_s_eff": (0, 1_000_000),
    "tok_s_visible": (0, 1_000_000), "prompt_tok_s": (0, 10_000_000),
    "reasoning_ratio": (0, 100_000),
    "tok_in": (0, 100_000_000), "tok_out": (0, 100_000_000),
    "tok_reason": (0, 100_000_000), "tok_answer": (0, 100_000_000),
    "ram_before": (0, 100_000), "ram_peak": (0, 100_000),
    "hw_cores": (1, 4096), "hw_ram_gb": (1, 4096), "hash_version": (1, 99),
}
MAXLEN = {"app_version": 20, "hw_chip": 80, "hw_gpu": 90, "hw_os": 60, "server": 80,
          "model": 200, "prompt_lang": 8, "no_reasoning_fields": 500}
HEX12 = re.compile(r"^[0-9a-f]{12}$")
STAMP = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


def _reject_constant(value):
    raise ValueError(f"value not allowed: {value}")


def _check_num(errors, obj, key, path):
    if key not in obj:
        return
    v = obj[key]
    if v is None:
        if key not in NULLABLE:
            errors.append(f"{path}.{key}: null non ammesso")
        return
    if isinstance(v, bool) or not isinstance(v, (int, float)) or math.isnan(v):
        errors.append(f"{path}.{key}: serve un numero, c'è {v!r}")
        return
    lo, hi = RANGES[key]
    if not lo <= v <= hi:
        errors.append(f"{path}.{key}: {v} fuori dall'intervallo [{lo}, {hi}]")


def _check_str(errors, obj, key, path, required=True):
    if key not in obj:
        if required:
            errors.append(f"{path}.{key}: manca")
        return
    v = obj[key]
    if not isinstance(v, str) or (required and not v):
        errors.append(f"{path}.{key}: serve una stringa non vuota")
        return
    if len(v) > MAXLEN.get(key, 1000):
        errors.append(f"{path}.{key}: troppo lunga ({len(v)} caratteri)")


def check_run(run, path) -> list[str]:
    errors = []
    if not isinstance(run, dict):
        return [f"{path}: non è un oggetto"]
    missing = RUN_KEYS - set(run)
    extra = set(run) - RUN_KEYS
    if missing:
        errors.append(f"{path}: campi mancanti {sorted(missing)}")
    if extra:
        errors.append(f"{path}: campi sconosciuti {sorted(extra)}")
    for key in ("ts", "server", "model", "prompt_lang"):
        _check_str(errors, run, key, path)
    if run.get("prompt_type") not in ("short", "long", "cache"):
        errors.append(f"{path}.prompt_type: deve essere short, long o cache")
    if not isinstance(run.get("cold"), bool):
        errors.append(f"{path}.cold: serve true/false")
    if not isinstance(run.get("no_reasoning"), bool):
        errors.append(f"{path}.no_reasoning: serve true/false")
    if not isinstance(run.get("estimated"), bool):
        errors.append(f"{path}.estimated: serve true/false")
    if not isinstance(run.get("split_estimated"), bool):
        errors.append(f"{path}.split_estimated: serve true/false")
    _check_str(errors, run, "no_reasoning_fields", path, required=False)
    for key in RANGES:
        if key in RUN_KEYS:
            _check_num(errors, run, key, path)
    for key in ("prompt_hash", "prompt_hash_content", "prompt_hash_params"):
        v = run.get(key)
        if not (isinstance(v, str) and HEX12.match(v)):
            errors.append(f"{path}.{key}: servono 16 caratteri esadecimali minuscoli")
    if isinstance(run.get("ts"), str) and not STAMP.match(run["ts"]):
        errors.append(f"{path}.ts: formato atteso AAAA-MM-GG HH:MM:SS")
    return errors


def check_machine(machine, path) -> list[str]:
    errors = []
    if not isinstance(machine, dict):
        return [f"{path}: machine non è un oggetto"]
    missing = MACHINE_KEYS - set(machine)
    extra = set(machine) - MACHINE_KEYS
    if missing:
        errors.append(f"{path}: campi machine mancanti {sorted(missing)}")
    if extra:
        errors.append(f"{path}: campi machine sconosciuti {sorted(extra)}")
    for key in ("hw_chip", "hw_os"):
        _check_str(errors, machine, key, path)
    _check_str(errors, machine, "hw_gpu", path, required=False)
    for key in ("hw_cores", "hw_ram_gb"):
        _check_num(errors, machine, key, path)
    if not isinstance(machine.get("hw_estimated"), bool):
        errors.append(f"{path}.hw_estimated: serve true/false")
    return errors


def check_submission(data, name) -> list[str]:
    errors = []
    if not isinstance(data, dict):
        return [f"{name}: non è un oggetto JSON"]
    missing = TOP_KEYS - set(data)
    extra = set(data) - TOP_KEYS
    if missing:
        errors.append(f"{name}: campi mancanti {sorted(missing)}")
    if extra:
        errors.append(f"{name}: campi sconosciuti {sorted(extra)}")
    if data.get("schema_version") != 1:
        errors.append(f"{name}: schema_version deve essere 1")
    _check_str(errors, data, "app_version", name)
    if isinstance(data.get("submitted_at"), str) and not STAMP.match(data["submitted_at"]):
        errors.append(f"{name}.submitted_at: formato atteso AAAA-MM-GG HH:MM:SS")
    errors += check_machine(data.get("machine", {}), name)
    runs = data.get("runs")
    if not isinstance(runs, list) or not 1 <= len(runs) <= 500:
        errors.append(f"{name}.runs: serve un elenco da 1 a 500 run")
    else:
        for i, run in enumerate(runs):
            errors += check_run(run, f"{name}.runs[{i}]")
    return errors


def load_file(path: Path):
    """Legge il JSON rifiutando NaN e Infinity (json Python li accetta in default)."""
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant)


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv[1:]] or sorted((ROOT / "runs").rglob("*.json"))
    bad = 0
    for path in files:
        try:
            data = load_file(path)
        except (ValueError, OSError) as e:
            print(f"✘ {path}: file illeggibile: {e}")
            bad += 1
            continue
        errors = check_submission(data, str(path.relative_to(ROOT) if ROOT in path.parents else path))
        if errors:
            bad += 1
            for e in errors:
                print(f"✘ {e}")
    if bad:
        print(f"\n{bad} file invalidi su {len(files)}")
        return 1
    print(f"✔ {len(files)} file validi")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
