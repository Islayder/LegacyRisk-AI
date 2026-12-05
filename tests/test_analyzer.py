import unittest
import io
import zipfile
from analyzer import analyze, read_zip
from demo import DEMO, TEST_SOURCE

class AnalyzerTests(unittest.TestCase):
    def test_cycle_and_impact(self):
        r = analyze(DEMO)
        self.assertIn(["orders.py","payments.py"],r["cycles"])
        rows = {x["module"]:x for x in r["modules"]}
        self.assertEqual(rows["database.py"]["impact"],3)
        self.assertGreaterEqual(rows["orders.py"]["max_cc"],6)
    def test_characterization(self):
        before = {x["module"]:x for x in analyze(DEMO)["modules"]}
        after = {x["module"]:x for x in analyze(dict(DEMO, **{"tests/test_payments.py":TEST_SOURCE}))["modules"]}
        self.assertEqual(before["payments.py"]["intervention"]-after["payments.py"]["intervention"],25)
        self.assertEqual(before["payments.py"]["permanence"],after["payments.py"]["permanence"])
    def test_zip(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("a.py","x=1")
        self.assertEqual(read_zip(buf.getvalue()),{"a.py":"x=1"})
    def test_syntax_error(self):
        self.assertIn("bad.py",analyze({"bad.py":"def :"})["parse_errors"])

if __name__ == "__main__":
    unittest.main()
