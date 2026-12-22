"""Test della condivisione: file di submission, guardie di schema e push
device-flow contro un finto GitHub (ThreadingHTTPServer).

Avvio: python -m unittest discover tests
"""

import base64
import importlib.util
import json
import re
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tokenrace import hardware, share

# Ordine completo delle chiavi di una riga CSV: le esistenti non si toccano né
# si riordinano, le nuove vanno in fondo (regola di AGENTS.md). Se questo test
# fallisce in modo diverso da «hw_* nuove in fondo», è cambiata la forma del CSV.
CSV_ORDER = [
    "ts", "server", "url", "model", "prompt_type", "prompt_lang", "run", "cold",
    "temperature", "seed", "max_tokens", "repetitions", "no_reasoning",
    "no_reasoning_fields", "ttft", "tok_s_gen", "tok_s_eff", "total", "tok_in",
    "tok_out", "tok_reason", "tok_answer", "prompt_tok_s", "ram_before",
    "ram_peak", "estimated", "split_estimated", "ttft_answer", "tok_s_visible",
    "reasoning_ratio", "prompt_hash", "prompt_hash_content", "prompt_hash_params",
    "hash_version",
    "hw_chip", "hw_cores", "hw_ram_gb", "hw_gpu", "hw_os", "hw_estimated",
]

TARGET = "ernext/tokenrace"


def fake_row(run: int = 1) -> dict:
    """Riga completa come la produce make_row (chiavi nell'ordine del CSV)."""
    return {
        "ts": "2026-12-22 15:00:00", "server": "Ollama", "url": "http://localhost:11434/v1",
        "model": "qwen3:8b", "prompt_type": "short", "prompt_lang": "en", "run": run,
        "cold": run == 1, "temperature": 0.0, "seed": 42, "max_tokens": 512,
        "repetitions": 3, "no_reasoning": False, "no_reasoning_fields": "",
        "ttft": 0.25, "tok_s_gen": 40.2, "tok_s_eff": 38.1, "total": 13.4,
        "tok_in": 31, "tok_out": 512, "tok_reason": 0, "tok_answer": 512,
        "prompt_tok_s": 124.0, "ram_before": 10.1, "ram_peak": 11.2,
        "estimated": False, "split_estimated": False, "ttft_answer": 0.25,
        "tok_s_visible": 38.1, "reasoning_ratio": 0.0, "prompt_hash": "0" * 12,
        "prompt_hash_content": "1" * 12, "prompt_hash_params": "2" * 12,
        "hash_version": 2, **hardware.detect(),
    }


def submission(rows=None):
    return share.build_submission(rows or [fake_row(1), fake_row(2)], hardware.detect(),
                                  "1.1.0-test")


class SubmissionTest(unittest.TestCase):
    def test_shape(self):
        sub = submission()
        self.assertEqual(list(sub), ["schema_version", "submitted_at", "app_version",
                                     "machine", "runs"])
        self.assertEqual(sub["schema_version"], share.SUBMISSION_VERSION)
        self.assertEqual(set(sub["machine"]), set(share.MACHINE_KEYS))
        self.assertEqual(len(sub["runs"]), 2)

    def test_runs_lose_url_and_hardware(self):
        for run in submission()["runs"]:
            self.assertNotIn("url", run)
            for key in share.MACHINE_KEYS:
                self.assertNotIn(key, run)

    def test_same_rows_same_file(self):
        """submitted_at deriva dai run: la stessa sessione produce lo stesso file."""
        a = share.share_files(submission(), "tester")
        b = share.share_files(submission(), "tester")
        self.assertEqual(a, b)

    def test_filename_pattern(self):
        path = share.submission_filename("Valerio Dolci", "2026-12-22 15:00:00")
        self.assertEqual(path, "registry/runs/2026/12/valerio-dolci-20261222-150000.json")

    def test_build_without_rows_fails_cleanly(self):
        with self.assertRaises(share.ShareError):
            share.build_submission([], hardware.detect(), "1.1.0")

    def test_body_mentions_machine_and_runs(self):
        sub = submission()
        body = share.submission_body(sub, "runs/2026/12/tester-x.json")
        self.assertIn("**Machine:**", body)
        self.assertIn("qwen3:8b", body)
        self.assertIn("| 1 |", body)


class SchemaParityTest(unittest.TestCase):
    """Guardia: le chiavi generate devono coincidere con schema.json e con il
    validatore del registro. Se il CSV cambia e queste divergono, il test urla."""

    @classmethod
    def setUpClass(cls):
        with open("registry/schema.json", encoding="utf-8") as f:
            cls.schema = json.load(f)
        spec = importlib.util.spec_from_file_location("registry_validate",
                                                      "registry/tools/validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def test_run_keys_match_schema(self):
        run_keys = set(submission()["runs"][0])
        self.assertEqual(run_keys, set(self.schema["definitions"]["run"]["required"]))
        self.assertEqual(run_keys, set(self.validate.RUN_KEYS))

    def test_top_level_keys_match(self):
        self.assertEqual(set(submission()), set(self.schema["required"]))
        self.assertEqual(set(self.schema["required"]), set(self.validate.TOP_KEYS))

    def test_generated_file_passes_registry_validator(self):
        sub = submission()
        self.assertEqual(self.validate.check_submission(sub, "test.json"), [])

    def test_validator_rejects_garbage(self):
        bad = submission()
        bad["runs"][0]["tok_s_eff"] = 9e9          # fuori bounds
        bad["runs"][1]["prompt_hash"] = "zz"       # hash non valido
        self.assertTrue(self.validate.check_submission(bad, "test.json"))

    def test_bundled_index_readable(self):
        """registry/index.json deve esserci e leggibile: è lo snapshot nel pacchetto."""
        with open("registry/index.json", encoding="utf-8") as f:
            index = json.load(f)
        self.assertEqual(index["schema_version"], 1)
        self.assertIsInstance(index["runs"], list)


class CsvOrderGuardTest(unittest.TestCase):
    def test_make_row_key_order(self):
        import app  # Streamlit si importa fuori dal runtime: basta la funzione pura
        ctx = {"server": type("S", (), {"name": "Ollama"})(), "base_url": "http://x/v1",
               "model": "m", "preset": "short", "lang": "en",
               "params": {"temperature": 0.0, "seed": 42, "max_tokens": 512,
                          "repetitions": 3, "no_reasoning": None},
               "prompt_hash": "0" * 12, "prompt_hash_content": "1" * 12,
               "prompt_hash_params": "2" * 12, "hash_version": 2, "hw": hardware.detect()}
        m = {k: 0 for k in ("ttft", "tok_s_gen", "tok_s_eff", "total", "tok_in", "tok_out",
                            "tok_reason", "tok_answer", "prompt_tok_s", "ram_before",
                            "ram_peak", "ttft_answer", "tok_s_visible", "reasoning_ratio")}
        m.update(estimated=False, split_estimated=False)
        row = app.make_row(ctx, 1, m)
        self.assertEqual(list(row), CSV_ORDER)


# ---------------------------------------------------------------------------
# Finto GitHub: device flow + fork + file + pull request
# ---------------------------------------------------------------------------

class FakeGitHub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj=None):
        body = json.dumps(obj if obj is not None else {}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
        return json.loads(raw or b"{}")

    def do_GET(self):
        s = self.server
        if self.path == "/user":
            self._send(200, {"login": s.login})
        elif self.path == f"/repos/{TARGET}":
            self._send(200, {"default_branch": "main",
                             "permissions": {"push": s.push_on_target}})
        elif self.path == f"/repos/{s.login}/tokenrace":
            self._send(200, {"default_branch": "main"}) if s.fork_created \
                else self._send(404, {"message": "Not Found"})
        elif self.path.startswith(f"/repos/{s.login}/tokenrace/git/ref/"):
            self._send(200, {"object": {"sha": "basesha123"}})
        else:
            self._send(404, {"message": f"unexpected GET {self.path}"})

    def do_POST(self):
        s, body = self.server, self._body()
        if self.path == "/login/device/code":
            s.calls.append("device_code")
            self._send(200, {"device_code": "DC", "user_code": "ABCD-1234",
                             "verification_uri": "http://github.test/login/device",
                             "interval": 0, "expires_in": 60})
        elif self.path == "/login/oauth/access_token":
            s.token_polls += 1
            if s.token_polls == 1:
                self._send(200, {"error": "authorization_pending"})
            elif s.token_error:
                self._send(200, {"error": s.token_error})
            else:
                self._send(200, {"access_token": "ghu_test", "token_type": "bearer"})
        elif self.path == f"/repos/{TARGET}/forks":
            s.calls.append("fork")
            s.fork_created = True
            self._send(202, {})
        elif self.path == f"/repos/{s.login}/tokenrace/git/refs":
            s.ref = body
            self._send(201, body)
        elif self.path == f"/repos/{TARGET}/pulls":
            s.pr = body
            self._send(201, {"html_url": "http://github.test/pull/1"})
        else:
            self._send(404, {"message": f"unexpected POST {self.path}"})

    def do_PUT(self):
        s, body = self.server, self._body()
        if self.path.startswith(f"/repos/{s.login}/tokenrace/contents/registry/runs/"):
            s.file_put = (self.path, body)
            self._send(201, {})
        else:
            self._send(404, {"message": f"unexpected PUT {self.path}"})


class PushFlowTest(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), FakeGitHub)
        self.server.login = "tester"
        self.server.push_on_target = False
        self.server.fork_created = False
        self.server.token_polls = 0
        self.server.token_error = None
        self.server.calls = []
        self.server.ref = None
        self.server.file_put = None
        self.server.pr = None
        self.thread = __import__("threading").Thread(target=self.server.serve_forever,
                                                     daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.noop = lambda _s: None

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def test_device_flow_returns_token(self):
        flow = share.start_device_flow("client-id", github_base=self.base)
        self.assertEqual(flow["user_code"], "ABCD-1234")
        token = share.poll_device_flow("client-id", flow, github_base=self.base,
                                       sleep=self.noop)
        self.assertEqual(token, "ghu_test")
        self.assertGreaterEqual(self.server.token_polls, 2)  # un pending, poi il token

    def test_device_flow_denied(self):
        self.server.token_error = "access_denied"
        flow = share.start_device_flow("client-id", github_base=self.base)
        with self.assertRaises(share.ShareError) as ctx:
            share.poll_device_flow("client-id", flow, github_base=self.base,
                                   sleep=self.noop)
        self.assertEqual(ctx.exception.code, "auth_denied")

    def test_full_push_opens_pull_request(self):
        flow = share.start_device_flow("client-id", github_base=self.base)
        token = share.poll_device_flow("client-id", flow, github_base=self.base,
                                       sleep=self.noop)
        res = share.push_submission(token, TARGET, submission(), api_base=self.base,
                                    sleep=self.noop)
        self.assertEqual(res["pr_url"], "http://github.test/pull/1")
        self.assertRegex(res["filename"],
                         r"^registry/runs/\d{4}/\d{2}/tester-\d{8}-\d{6}\.json$")
        # fork creato perché tester non può scrivere sul target
        self.assertIn("fork", self.server.calls)
        # branch creato dal default branch del target
        self.assertEqual(self.server.ref["ref"], f"refs/heads/{res['branch']}")
        self.assertEqual(self.server.ref["sha"], "basesha123")
        # il file committato è esattamente il JSON della submission
        path, put = self.server.file_put
        self.assertTrue(path.endswith(res["filename"]))
        self.assertEqual(json.loads(base64.b64decode(put["content"])), submission())
        # PR verso il target, head sul fork
        self.assertEqual(self.server.pr["head"], f"tester:{res['branch']}")
        self.assertEqual(self.server.pr["base"], "main")
        self.assertIn("Self-reported", self.server.pr["body"])

    def test_maintainer_writes_without_fork(self):
        self.server.push_on_target = True
        self.server.login = "ernext"
        res = share.push_submission("tok", TARGET, submission(), api_base=self.base,
                                    sleep=self.noop)
        self.assertNotIn("fork", self.server.calls)
        self.assertEqual(self.server.pr["head"], res["branch"])  # stesso repo, no «user:»


if __name__ == "__main__":
    unittest.main()
