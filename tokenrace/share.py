"""Condivisione dei risultati: file JSON standard e push con un click (1.1.0).

Il registro pubblico dei risultati è la cartella registry/ di questo repository:
ogni contributore invia i propri run aprendo una pull request; la CI valida i
file e rigenera registry/index.json, che l'app legge per i grafici della sezione
«Community». Una copia di index.json viaggia dentro il pacchetto, così la galleria
funziona anche offline (come snapshot datato).

Due cammini:
- push con un click: OAuth device flow (l'utente inserisce un codice nel browser,
  non deve creare nessun token) e API REST per fork, file e pull request. Il
  client_id dell'OAuth app è pubblico per progettazione: il device flow non ha
  alcun segreto da incorporare nell'app distribuita;
- manuale: JSON con nome file standard + istruzioni per aprire la PR da web,
  sempre disponibile (anche senza client_id configurato).

Le stringhe del file generato non vengono mai rese come HTML: è l'app a mostrarle
in tabelle di solo testo. Il campo «url» del CSV non finisce nel file (può
contenere nomi di macchine in rete); l'hardware sta una sola volta nel blocco
«machine», non in ogni run.
"""

import base64
import json
import re
import time
import unicodedata

import requests

API_BASE = "https://api.github.com"
GITHUB_BASE = "https://github.com"
SUBMISSION_VERSION = 1

# Campi della riga CSV che non finiscono nei run del file: l'url può contenere
# nomi di macchine in rete, l'hardware sta nel blocco «machine» una volta sola.
RUN_DROP = {"url", "hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated"}
MACHINE_KEYS = ("hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated")


class ShareError(Exception):
    """Errore da mostrare all'utente (chiavi share.err_* in locales/*.toml)."""

    def __init__(self, code: str, **params):
        super().__init__(code)
        self.code = code
        self.params = params


# ---------------------------------------------------------------------------
# File di submission
# ---------------------------------------------------------------------------

def slug(text: str, max_len: int = 40) -> str:
    """Nome sicuro per percorsi git: minuscole, lettere numeri e trattini."""
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:max_len].strip("-") or "anon"


def build_submission(rows: list[dict], hw: dict, app_version: str) -> dict:
    """File del registro: un blocco «machine» + i run della sessione.

    Lo schema_version blocca il formato: chi legge il registro sa quali campi
    trovare. submitted_at deriva dai run (il più recente), così lo stesso elenco
    di righe produce sempre lo stesso file: è l'impronta usata per non spingere
    due volte la stessa sessione.
    """
    if not rows:
        raise ShareError("no_runs")
    return {
        "schema_version": SUBMISSION_VERSION,
        "submitted_at": max(r["ts"] for r in rows),
        "app_version": app_version,
        "machine": {k: hw[k] for k in MACHINE_KEYS},
        "runs": [{k: v for k, v in r.items() if k not in RUN_DROP} for r in rows],
    }


def submission_filename(handle: str, submitted_at: str) -> str:
    """registry/runs/AAAA/MM/<handle>-<AAAAMMDD-HHMMSS>.json, handle slugato."""
    compact = re.sub(r"\D", "", submitted_at)[:14]
    return (f"registry/runs/{submitted_at[:4]}/{submitted_at[5:7]}/"
            f"{slug(handle)}-{compact[:8]}-{compact[8:]}.json")


def share_files(submission: dict, handle: str = "") -> tuple[str, str]:
    """(percorso nel registro, testo JSON) per il cammino manuale o il push."""
    path = submission_filename(handle or "anon", submission["submitted_at"])
    return path, json.dumps(submission, ensure_ascii=False, indent=2) + "\n"


def submission_title(submission: dict) -> str:
    models = sorted({r["model"] for r in submission["runs"]})
    shown = ", ".join(models[:3]) + (f" +{len(models) - 3}" if len(models) > 3 else "")
    return f"Results of {len(submission['runs'])} runs · {shown}"[:200]


def submission_body(submission: dict, path: str) -> str:
    """Corpo della pull request: tabellina dei run e riga macchina, in inglese
    (il registro è pubblico)."""
    m = submission["machine"]
    machine = (f"{m['hw_chip']} · {m['hw_cores']} cores · {m['hw_ram_gb']} GB RAM"
               + (f" · {m['hw_gpu']}" if m["hw_gpu"] else "") + f" · {m['hw_os']}")
    lines = [
        f"Self-reported results sent with TokenRace {submission['app_version']}.",
        "",
        f"**Machine:** {machine}"
        + (" · _hardware fields estimated_" if m["hw_estimated"] else ""),
        "",
        "| run | server | model | preset | cold | TTFT (s) | tok/s eff |",
        "|---:|---|---|---|:--:|---:|---:|",
    ]
    for r in submission["runs"]:
        lines.append(f"| {r['run']} | {r['server']} | {r['model']} | {r['prompt_type']} "
                     f"| {'yes' if r['cold'] else ''} | {r['ttft']:.2f} "
                     f"| {(r['tok_s_eff'] or 0):.1f} |")
    lines += ["", f"File: `{path}` · runs comparable by `prompt_hash_params` "
              f"(hash_version {submission['runs'][0]['hash_version']}).",
              "",
              "Checklist: [x] measured with TokenRace · [x] hardware fields not edited "
              "by hand · [x] I consent to publishing these numbers · "
              "[x] no private hostnames (the `url` column is excluded by design)"]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# OAuth device flow (login senza token da creare)
# ---------------------------------------------------------------------------

def _json_or_fail(r) -> dict:
    if r.status_code >= 400:
        raise ShareError("http", status=r.status_code, detail=_error_message(r))
    return r.json()


def _error_message(r) -> str:
    try:
        return (r.json().get("message") or r.text)[:200]
    except ValueError:
        return r.text[:200]


def start_device_flow(client_id: str, scope: str = "public_repo",
                      github_base: str = GITHUB_BASE) -> dict:
    """Richiede il codice da mostrare all'utente (device_code, user_code, ...)."""
    d = _json_or_fail(requests.post(
        github_base + "/login/device/code",
        json={"client_id": client_id, "scope": scope},
        headers={"Accept": "application/json"}, timeout=(5, 30)))
    if "device_code" not in d:
        raise ShareError("flow_start")
    return d


def poll_device_flow(client_id: str, flow: dict, timeout_s: float = 600.0,
                     github_base: str = GITHUB_BASE, sleep=time.sleep) -> str:
    """Chiama ogni interval finché l'utente conferma nel browser; ritorna il token."""
    interval = max(1, int(flow.get("interval", 5)))
    deadline = time.monotonic() + min(timeout_s, int(flow.get("expires_in", 900)))
    while time.monotonic() < deadline:
        sleep(interval)
        d = _json_or_fail(requests.post(
            github_base + "/login/oauth/access_token",
            json={"client_id": client_id, "device_code": flow["device_code"],
                  "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
            headers={"Accept": "application/json"}, timeout=(5, 30)))
        if d.get("access_token"):
            return d["access_token"]
        error = d.get("error", "unknown")
        if error == "authorization_pending":
            continue
        if error == "slow_down":
            interval += 5
            continue
        raise ShareError("auth_denied", error=error)
    raise ShareError("auth_timeout")


# ---------------------------------------------------------------------------
# API REST: fork, file, pull request (niente binario git)
# ---------------------------------------------------------------------------

def _gh(token: str, method: str, path: str, api_base: str = API_BASE, **kw):
    return requests.request(method, api_base + path, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"}, timeout=(5, 30), **kw)


def whoami(token: str, api_base: str = API_BASE) -> str:
    return _json_or_fail(_gh(token, "GET", "/user", api_base))["login"]


def _repo_info(token: str, repo: str, api_base: str) -> dict | None:
    r = _gh(token, "GET", f"/repos/{repo}", api_base)
    return _json_or_fail(r) if r.status_code == 200 else None


def ensure_fork(token: str, target: str, api_base: str = API_BASE,
                sleep=time.sleep) -> tuple[str, str]:
    """Dove scrivere: il repository target se l'utente può spingere (mantainer),
    altrimenti il suo fork, creato se manca. Ritorna (utente, repository)."""
    me = whoami(token, api_base)
    info = _repo_info(token, target, api_base)
    if info is None:
        raise ShareError("http", status=404, detail=f"repository {target} not found")
    if (info.get("permissions") or {}).get("push"):
        return me, target
    fork = f"{me}/{target.split('/', 1)[1]}"
    if _repo_info(token, fork, api_base) is None:
        _json_or_fail(_gh(token, "POST", f"/repos/{target}/forks", api_base))
        for _ in range(20):
            sleep(2)
            if _repo_info(token, fork, api_base) is not None:
                break
        else:
            raise ShareError("fork_wait")
    return me, fork


def push_submission(token: str, target: str, submission: dict,
                    api_base: str = API_BASE, sleep=time.sleep) -> dict:
    """Apre la pull request: branch sul fork, commit del file, PR.

    Ritorna {"filename", "branch", "pr_url"}. Un branch già esistente (sessione
    spinta due volte) prova un suffisso, poi rinuncia con un errore chiaro.
    """
    me, fork = ensure_fork(token, target, api_base, sleep)
    path, text = share_files(submission, me)
    branch_base = "sub/" + path.rsplit("/", 1)[1][:-len(".json")]
    base = _repo_info(token, target, api_base)["default_branch"]
    sha = _json_or_fail(_gh(token, "GET", f"/repos/{fork}/git/ref/heads/{base}",
                            api_base))["object"]["sha"]
    branch = ""
    for suffix in ("", "-2", "-3"):
        r = _gh(token, "POST", f"/repos/{fork}/git/refs", api_base,
                json={"ref": f"refs/heads/{branch_base}{suffix}", "sha": sha})
        if r.status_code == 201:
            branch = branch_base + suffix
            break
        if r.status_code != 422:
            raise ShareError("http", status=r.status_code, detail=_error_message(r))
    if not branch:
        raise ShareError("branch_exists")
    _json_or_fail(_gh(token, "PUT", f"/repos/{fork}/contents/{path}", api_base, json={
        "message": f"Results from {me} ({len(submission['runs'])} runs)",
        "content": base64.b64encode(text.encode("utf-8")).decode(),
        "branch": branch}))
    head = branch if fork == target else f"{me}:{branch}"
    pr = _json_or_fail(_gh(token, "POST", f"/repos/{target}/pulls", api_base, json={
        "title": submission_title(submission), "head": head, "base": base,
        "body": submission_body(submission, path)}))
    return {"filename": path, "branch": branch, "pr_url": pr["html_url"]}


# ---------------------------------------------------------------------------
# Lettura dell'indice pubblico
# ---------------------------------------------------------------------------

def fetch_index(url: str) -> dict | None:
    """Indice del registro, o None se offline/assente. Timeout corti: la sezione
    Community non deve mai bloccare l'avvio dell'app."""
    try:
        r = requests.get(url, timeout=(3, 10))
        return r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None
