"""Test del passaporto hardware (tokenrace/hardware.py).

Avvio: python -m unittest discover tests
"""

import unittest

from tokenrace import hardware


class RunCmdTest(unittest.TestCase):
    def test_missing_command_returns_empty(self):
        self.assertEqual(hardware._run(["tokenrace-no-such-command"]), "")

    def test_timeout_returns_empty(self):
        self.assertEqual(hardware._run(["sleep", "5"], timeout=0.2), "")


class DetectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hw = hardware.detect()

    def test_keys_in_order(self):
        self.assertEqual(list(self.hw), list(hardware.HW_KEYS))

    def test_types_and_ranges(self):
        self.assertIsInstance(self.hw["hw_chip"], str)
        self.assertTrue(self.hw["hw_chip"])
        self.assertIsInstance(self.hw["hw_os"], str)
        self.assertTrue(self.hw["hw_os"])
        self.assertIsInstance(self.hw["hw_gpu"], str)
        self.assertIsInstance(self.hw["hw_cores"], int)
        self.assertGreaterEqual(self.hw["hw_cores"], 1)
        self.assertIsInstance(self.hw["hw_ram_gb"], int)
        self.assertGreaterEqual(self.hw["hw_ram_gb"], 1)
        self.assertIsInstance(self.hw["hw_estimated"], bool)

    def test_truncation_limits(self):
        self.assertLessEqual(len(self.hw["hw_chip"]), 80)
        self.assertLessEqual(len(self.hw["hw_gpu"]), 90)
        self.assertLessEqual(len(self.hw["hw_os"]), 60)


if __name__ == "__main__":
    unittest.main()
