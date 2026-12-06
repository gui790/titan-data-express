import csv
import tempfile
import unittest
from pathlib import Path
from clean_csv import clean

class CleanerTests(unittest.TestCase):
    def test_cleanup(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            dest = Path(folder) / "output.csv"
            source.write_text("SKU;Nome;Categoria\n A001 ;Caderno;Papelaria\nA001;Caderno;Papelaria\nA002;Caneta;\n;;\n", encoding="utf-8")
            original = source.read_bytes()
            stats = clean(source, dest)
            self.assertEqual((stats["input"], stats["output"], stats["duplicates"], stats["blank"], stats["empty"]), (4,2,1,1,1))
            self.assertEqual(source.read_bytes(), original)
            with dest.open(encoding="utf-8-sig", newline="") as f:
                self.assertEqual(list(csv.reader(f, delimiter=";")), [["SKU","Nome","Categoria"],["A001","Caderno","Papelaria"],["A002","Caneta",""]])
            with self.assertRaises(FileExistsError):
                clean(source, dest)

    def test_malformed(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            dest = Path(folder) / "output.csv"
            source.write_text("A;B\n1;2;3\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                clean(source, dest)
            self.assertFalse(dest.exists())

    def test_numbers_and_formulas(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            dest = Path(folder) / "output.csv"
            source.write_text("Valor;Nota\n-12,50;=1+1\n+150;@SUM(A1)\n", encoding="utf-8")
            stats = clean(source, dest)
            self.assertEqual(stats["neutralized"], 2)
            with dest.open(encoding="utf-8-sig", newline="") as f:
                self.assertEqual(list(csv.reader(f, delimiter=";")), [["Valor","Nota"],["-12,50","'=1+1"],["+150","'@SUM(A1)"]])

if __name__ == "__main__":
    unittest.main()
