"""Passaporto hardware della macchina che misura (1.1.0).

Le righe del CSV e i file del registro dei risultati portano CPU/SoC, core, RAM,
GPU e sistema operativo: senza queste informazioni un numero non è confrontabile.

Best effort, senza dipendenze nuove: sysctl e /proc per il processore, psutil per
la RAM, nvidia-smi solo se presente. I comandi esterni hanno timeout brevi e non
fanno mai fallire nulla: un campo non rilevato si segna con hw_estimated = True.
"""

import platform
import re
import subprocess

import psutil

# Chiavi del passaporto, in quest'ordine anche nel CSV (in fondo, dopo hash_version)
HW_KEYS = ("hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated")


def _run(cmd: list[str], timeout: float = 2.0) -> str:
    """ stdout del comando, '' se non funziona (comando assente, timeout, errore)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _os_name() -> str:
    """Sistema operativo con versione, es. «macOS 15.2», «Ubuntu 24.04.1 LTS»."""
    system = platform.system()
    if system == "Darwin":
        return f"macOS {platform.mac_ver()[0]}"
    if system == "Linux":
        try:
            with open("/etc/os-release", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        return line.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
        return f"Linux {platform.release()}"
    return f"{system} {platform.release()}".strip()


def _chip() -> tuple[str, bool]:
    """Nome di CPU/SoC e se è una stima. Fonti economiche, mai system_profiler."""
    system = platform.system()
    if system == "Darwin":
        name = _run(["sysctl", "-n", "machdep.cpu.brand_string"])
        if name:
            return name, False
        return platform.processor() or "Apple Silicon", True
    cpuinfo = ""
    if system == "Linux":
        try:
            with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as f:
                cpuinfo = f.read()
        except OSError:
            cpuinfo = ""
        # x86: «model name»; ARM (Raspberry, SoC ARM generici): «Model» o «Hardware»
        for pattern in (r"^model name\s*:\s*(.+)$", r"^Model\s*:\s*(.+)$",
                        r"^Hardware\s*:\s*(.+)$"):
            m = re.search(pattern, cpuinfo, re.MULTILINE)
            if m:
                return m.group(1).strip(), False
    name = platform.processor()
    return (name, False) if name else ("unknown", True)


def _gpus(chip: str) -> tuple[str, bool]:
    """GPU dedicate (nvidia-smi). Su Apple Silicon la GPU è dentro il SoC: si
    dichiara l'integrità senza inventare modelli, e non è una stima."""
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return f"Integrated in {chip}", False
    out = _run(["nvidia-smi", "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits"])
    gpus = []
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if not parts or not parts[0]:
            continue
        if len(parts) > 1 and parts[1].isdigit():
            gpus.append(f"{parts[0]} {int(parts[1]) // 1024} GB")
        else:
            gpus.append(parts[0])
    if gpus:
        return " + ".join(gpus), False
    return "", True  # nessuna GPU rilevata: può esserci (AMD, Intel) ma non la vediamo


def detect() -> dict:
    """Passaporto hardware con le chiavi di HW_KEYS. Non solleva mai eccezioni."""
    try:
        chip, chip_est = _chip()
    except Exception:
        chip, chip_est = "unknown", True
    cores = psutil.cpu_count(logical=False) or psutil.cpu_count() or 0
    ram_gb = round(psutil.virtual_memory().total / 1024**3)
    try:
        gpu, gpu_est = _gpus(chip)
    except Exception:
        gpu, gpu_est = "", True
    return {
        "hw_chip": chip[:80],
        "hw_cores": cores,
        "hw_ram_gb": ram_gb,
        "hw_gpu": gpu[:90],
        "hw_os": _os_name()[:60],
        "hw_estimated": bool(chip_est or gpu_est or not cores),
    }
