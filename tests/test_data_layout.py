import os
import tempfile
import unittest
from pathlib import Path

from evaluation.loader import ROOT, load, resolve_path
from evaluation.linearity import evaluate
from evaluation.uniformity import get_ddt


class DataLayoutTests(unittest.TestCase):
    def test_old_directory_removed(self):
        self.assertFalse((ROOT / "sboxes").exists())

    def test_aes(self):
        sbox = load("data/clasics/aes.json")
        self.assertEqual(evaluate(sbox), 112)
        self.assertEqual(get_ddt(sbox)[1:].max(), 4)

    def test_selected_tables(self):
        for name, n in (("nuestro 5.v1.json", 5), ("nuestro 5.v2.json", 5),
                        ("nuestro 5.v3.json", 5), ("nuestro 6.json", 6)):
            with self.subTest(name=name):
                sbox = load(f"data/selected_sboxes/{n}x{n}/{name}")
                self.assertEqual(sbox.input_size, n)
                self.assertEqual(sbox.output_size, n)
                self.assertEqual(len(sbox.table), 1 << n)
                self.assertEqual(len(set(sbox.table)), 1 << n)

    def test_root_relative_loading(self):
        cwd = Path.cwd()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                os.chdir(tmp)
                self.assertEqual(load("data/clasics/aes.json").input_size, 8)
                self.assertEqual(resolve_path("nuestro 6.json"),
                                 ROOT / "data/selected_sboxes/6x6/nuestro 6.json")
        finally:
            os.chdir(cwd)

    def test_legacy_files(self):
        self.assertEqual(load("data/legacy/genetic1.json").input_size, 8)
        self.assertTrue(resolve_path("data/legacy/markov_variants.txt").is_file())


if __name__ == "__main__":
    unittest.main()
