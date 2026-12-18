import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
A, B, C = [ROOT / "skills" / s for s in ("alpha-factor-library", "backtest-bias-audit", "doc-to-alpha")]
sys.path[:0] = [str(ROOT)] + [str(skill / "scripts") for skill in (A, B, C)]
from alpha_runtime.runtime import run_alpha_compute
from alpha_runtime.selector import resolve_alpha_selection
from engine import compute_path, _synthetic_prices, run_clean
from integrations.tqx_daily import prepare, download
from validation import validate, interpret, FUNCTIONS
from toy import ToyAlphaEngine, make_toy_data


class Factors(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual([len(x) for x in resolve_alpha_selection({}).values()], [101, 158, 191])

    def test_factor_values(self):
        with tempfile.TemporaryDirectory() as out:
            r = run_alpha_compute(A / "examples/compute_input.json", output_dir=out)
            self.assertEqual(sum(r["finite_factor_counts"].values()), 4)
            self.assertFalse(r["skipped_count"])
            raw = pd.read_csv(A / "examples/synthetic.csv")
            price = raw[raw.symbol == "TESTA.US"].close
            got = pd.read_csv(Path(out) / "alpha158_values.csv")
            signal = got.loc[got.symbol == "TESTA.US", "alpha158.ma.p5"]
            np.testing.assert_allclose(signal, price.rolling(5).mean()/price, atol=1e-8)

    def test_missing_history(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "config.json"
            f.write_text(json.dumps({"market_data_csv_path": str(A / "examples/synthetic.csv"),
                                     "alpha_names": ["alpha158:alpha158.ma.p5"],
                                     "n_jobs": 1, "end_date": "20230103"}))
            report = run_alpha_compute(f, output_dir=d)
            self.assertEqual(report["finite_factor_counts"]["alpha158"], 0)
            self.assertEqual(report["all_missing"]["alpha158"], ["alpha158.ma.p5"])

    def test_duplicate_key(self):
        df = pd.read_csv(A / "examples/synthetic.csv").head(3)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            prepare(pd.concat([df, df]))

    def test_adapter(self):
        class Fake:
            def get_us_daily(self, **kwargs):
                return "us", kwargs

            def get_hk_daily(self, **kwargs):
                return "hk", kwargs
        for market in ["us", "hk"]:
            name, kw = download(Fake(), market, ["TEST"], "20230101", "20230201")
            self.assertEqual(name, market)
            self.assertIn("volume", kw["fields"])
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "raw.csv"
            source.write_text("DATE,SYMBOL,OPEN,HIGH,LOW,CLOSE,VOLUME\n2023-01-03,00700,2,3,1,2,60\n")
            dest = Path(d) / "converted"
            subprocess.run([sys.executable, ROOT/"integrations/tqx_daily.py", "--csv", source, "--out", dest], check=True)
            self.assertIn("20230103,00700,", (dest/"daily.csv").read_text())


class Experiment(unittest.TestCase):
    def test_selection_uses_training_only(self):
        prices = _synthetic_prices()
        case = compute_path(prices, .0005, .0005, 25)
        self.assertEqual(case["L"], 70)
        self.assertEqual(len(case["lam"]), 252)
        self.assertAlmostEqual(case["oos"]["sr"], -1.28372, places=4)
        prices.iloc[1050:] *= np.linspace(1, 2, 450)
        other = compute_path(prices, .0005, .0005, 25)
        self.assertEqual(case["best"][:2], other["best"][:2])
        self.assertNotEqual(case["best"][2], other["best"][2])

    def test_exposure_and_cost(self):
        gross, net, turn = run_clean(pd.Series([100, 110, 99]), pd.Series([0, 1, -1]), .01, 0)
        np.testing.assert_allclose(gross, [0, 0, -.1])
        np.testing.assert_allclose(turn, [0, 1, 2])
        np.testing.assert_allclose(net, [0, -.01, -.12])


class Formulas(unittest.TestCase):
    def test_all_functions(self):
        engine = ToyAlphaEngine(make_toy_data())
        args = {"adv": "5", "clip": "close, 0, 100", "correlation": "close, volume, 5",
                "covariance": "close, volume, 5", "min": "open, close", "max": "high, low"}
        self.assertEqual(len(FUNCTIONS), 27)
        for fn in FUNCTIONS:
            default = "close" if fn in ("log", "rank", "zscore", "scale", "abs", "sign") else "close, 5"
            with self.subTest(fn=fn):
                values, _ = interpret(f"{fn}({args.get(fn,default)})", engine)
                self.assertEqual(values.shape, (30, 5))

    def test_rejections(self):
        for expr in ("delay(rank(close), -1)", "returns(open,0)", "close[0]", "unknown",
                     "close.mean()", "close / 0", "close - close", "ts_mean(close, 5000)",
                     "np.log(close)", "1", "power(close,100)", "rank(close", "a * volume"):
            with self.subTest(expr=expr):
                self.assertEqual(validate([{"name":"bad", "expression":expr}])["failed"], 1)

    def test_prompt_and_report(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "out.txt"
            cmd = [sys.executable, C/"scripts/generate_alphas.py", "--output", file]
            subprocess.run(cmd+["--document", C/"examples/note.txt"], check=True)
            self.assertIn("short-term reversal", file.read_text())
            self.assertIn("ts_rank", file.read_text())
            rc = subprocess.run(cmd+["--alphas", C/"examples/rejected.json", "--correction-context"])
            self.assertEqual(rc.returncode, 1)
            self.assertEqual(len(json.loads(file.read_text())["retry"]), 2)

    def test_expressions(self):
        r = validate(json.loads((C/"examples/ideas.json").read_text()))
        self.assertEqual(r["passed"], 2)
        self.assertEqual(r["results"][1]["finite"], 125)
        self.assertIn("adv", r["results"][0]["unmapped"])
        self.assertTrue(r["results"][1]["qube_review"])

    def test_document_evidence(self):
        ideas = json.loads((C/"examples/ideas.json").read_text())
        note = (C/"examples/note.txt").read_text()
        checked = validate(ideas, note)
        self.assertEqual(checked["passed"], 2)
        self.assertEqual(checked["results"][0]["evidence"], ideas[0]["evidence"])
        self.assertEqual(validate(ideas, "Other research")["passed"], 0)
        ideas[0].pop("rationale")
        self.assertEqual(validate(ideas, note)["failed"], 1)

    def test_reversal_direction(self):
        data = make_toy_data()
        last = data.date.max()
        data.loc[data.date == last, "volume"] = [1, 10, 1000, 500000, 1e9]
        for sym, frame in data.groupby("symbol"):
            data.loc[frame.index[-2:], "close"] = [100.0, 95.0]
        expr = json.loads((C/"examples/ideas.json").read_text())[0]["expression"]
        values, _ = interpret(expr, ToyAlphaEngine(data))
        self.assertGreater(values.iloc[-1, -1], values.iloc[-1, 0])

    def test_skip_causes(self):
        from alpha_runtime.runtime import skip_reason
        self.assertIn("stub", skip_reason("alpha101", "alpha_056", None))
        self.assertIn("Missing benchmark", skip_reason("alpha191", "alpha_075", None))
        self.assertNotIn("Missing", skip_reason("alpha191", "alpha_181", {"close": True}))


class Benchmark(unittest.TestCase):
    def test_extra_coverage(self):
        cfg = json.loads((A / "examples/us-with-benchmark.json").read_text())
        cfg["alpha_names"] = ["alpha191:alpha_" + key for key in ["075","181","182","149"]]
        for key in ["market_data_csv_path", "benchmark_csv_path"]:
            cfg[key] = str(A / "examples" / cfg[key])
        with tempfile.TemporaryDirectory() as t:
            source = Path(t) / "input.json"
            source.write_text(json.dumps(cfg))
            actual = run_alpha_compute(source, output_dir=t)
            self.assertEqual(actual["finite_factor_counts"]["alpha191"], 3)
            self.assertEqual(actual["skipped_count"], 1)
