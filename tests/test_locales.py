"""Test di parità dei file di lingua: chiavi e segnaposto identici.

Le regole del progetto: ogni testo visibile sta in entrambi i file di lingua,
con la stessa chiave. Questo test è la guardia automatica di quella regola.

Avvio: python -m unittest discover tests
"""

import re
import tomllib
import unittest
from pathlib import Path

from tokenrace.config import load_defaults

PLACEHOLDER = re.compile(r"\{(\w+)\}")


def flat(data: dict, prefix: str = "") -> dict:
    """Chiavi appiattite «sezione.chiave» → valore foglia (solo stringhe)."""
    out = {}
    for key, value in data.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict):
            out.update(flat(value, path + "."))
        else:
            out[path] = value
    return out


class LocalesParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        languages = load_defaults()["ui"]["languages"]
        cls.texts = {}
        for code in languages:
            with open(Path("locales") / f"{code}.toml", "rb") as f:
                cls.texts[code] = flat(tomllib.load(f))
        cls.base = load_defaults()["ui"]["fallback_language"]

    def test_same_keys(self):
        for code, texts in self.texts.items():
            if code == self.base:
                continue
            missing = set(self.texts[self.base]) - set(texts)
            extra = set(texts) - set(self.texts[self.base])
            self.assertEqual((missing, extra), (set(), set()), f"{code}: chiavi diverse da {self.base}")

    def test_same_placeholders(self):
        for code, texts in self.texts.items():
            if code == self.base:
                continue
            for key, value in self.texts[self.base].items():
                if key not in texts:
                    continue
                self.assertEqual(set(PLACEHOLDER.findall(str(value))),
                                 set(PLACEHOLDER.findall(str(texts[key]))),
                                 f"{code}: segnaposto diversi in {key}")


if __name__ == "__main__":
    unittest.main()
