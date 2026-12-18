"""Bounded expression interpreter over six synthetic matrices. No Python evaluation."""
import ast
import math
import operator

import numpy as np
import pandas as pd

from toy import ToyAlphaEngine, make_toy_data

BINARY = {ast.Add: operator.add, ast.Sub: operator.sub,
          ast.Mult: operator.mul, ast.Div: operator.truediv}
WINDOW = set("ts_rank ts_zscore ts_mean ts_std ts_max ts_min ts_sum ts_argmax ts_argmin "
             "decay_linear correlation covariance delay delta returns adv".split())
FUNCTIONS = WINDOW | set("rank zscore scale sign log abs power signed_power min max clip".split())
NOTES = {
    "rank": "RANK fills missing ranks with zero in Qube.",
    "delay": "DELAY fills missing history with zero in Qube.",
    "returns": "RETURNS may divide by zero during Qube warm-up.",
    "ts_rank": "TS_RANK needs a full window in Qube. The toy engine allows partial windows.",
}


def interpret(expr, engine):
    if not isinstance(expr, str) or not 1 <= len(expr) <= 512:
        raise ValueError("Provide a formula of 1 to 512 characters.")
    root = ast.parse(expr.strip(), mode="eval").body
    if sum(1 for _ in ast.walk(root)) > 100:
        raise ValueError("Split the expression into smaller hypotheses.")
    used = set()

    def visit(node):
        if isinstance(node, ast.Name) and node.id in engine.matrices:
            used.add(node.id)
            return engine.matrices[node.id]
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if abs(node.value) <= 1e9:
                return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = visit(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            a, b = visit(node.left), visit(node.right)
            if not isinstance(a, pd.DataFrame) and not isinstance(b, pd.DataFrame):
                a, b = float(a), float(b)
            result = BINARY[type(node.op)](a, b)
            if not isinstance(result, pd.DataFrame) and not math.isfinite(result):
                raise ValueError("Use finite arithmetic.")
            return result
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            f = node.func.id
            if f not in FUNCTIONS:
                raise ValueError("Use only functions listed in alpha_ops.md.")
            used.add(f)
            args = [visit(arg) for arg in node.args]
            if f == "returns" and len(args) == 1:
                args.append(1)
            if f in WINDOW:
                expected = 1 if f == "adv" else 3 if f in {"correlation", "covariance"} else 2
                if len(args) != expected:
                    raise ValueError(f"Check the argument count for {f}.")
                if type(args[-1]) is not int or not 1 <= args[-1] <= 252:
                    raise ValueError(f"{f} needs a positive integer window (1–252). Negative lags use future data.")
            if f in ("power", "signed_power"):
                if len(args) != 2 or type(args[1]) not in (int, float) or abs(args[1]) > 8:
                    raise ValueError("Use a scalar power between -8 and 8.")
            method = {"min": "_min", "max": "_max"}.get(f, f)
            return getattr(engine, method)(*args)
        raise ValueError("Use the six allowed fields, named functions and + - * / only.")

    with np.errstate(all="ignore"):
        values = visit(root)
    if not isinstance(values, pd.DataFrame):
        raise ValueError("Return a date-by-symbol matrix.")
    return values, used


def validate(alphas, note=None):
    if not isinstance(alphas, list) or not 1 <= len(alphas) <= 50:
        raise ValueError("Expected a JSON array of 1 to 50 ideas.")
    data = make_toy_data()
    short = data[data.date.isin(sorted(data.date.unique())[:24])]
    full, prefix = ToyAlphaEngine(data), ToyAlphaEngine(short)
    rows = []
    names = set()
    for item in alphas:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("Each idea needs a name.")
        name = item["name"].strip()
        if name in names:
            raise ValueError("Use unique idea names.")
        names.add(name)
        expr = item.get("expression")
        row = dict(name=name, expression=expr, ok=False)
        for key in ("rationale", "evidence"):
            if isinstance(item.get(key), str):
                row[key] = item[key]
        try:
            if note is not None:
                if not row.get("rationale", "").strip():
                    raise ValueError("Describe the hypothesis in rationale.")
                quote = row.get("evidence", "").strip()
                if not quote or quote not in note:
                    raise ValueError("Supply a verbatim excerpt from the original note.")
                row["excerpt_found"] = True
            values, used = interpret(expr, full)
            earlier, _ = interpret(expr, prefix)
            a = values.to_numpy()
            if np.isinf(a).any() or np.isnan(a).mean() > .5 or np.nanmax(np.abs(a)) > 1e12:
                raise ValueError("Check denominators, domain, scale and available history.")
            if not np.allclose(a[:24], earlier.to_numpy(), equal_nan=True):
                raise ValueError("Past values changed after truncation. Recheck timing.")
            if not (earlier.std(axis=1) > 1e-12).any():
                raise ValueError("No cross-sectional variation. Revisit the ranking hypothesis.")
            notes = [NOTES[n] for n in sorted(used & NOTES.keys())]
            if "amount" in used:
                notes.append("Confirm turnover availability. Qube US daily data omits amount.")
            row.update(ok=True, finite=int(np.isfinite(a).sum()), shape=list(a.shape),
                       prefix_dates=24, qube_review=notes, unmapped=sorted((used & FUNCTIONS) - NOTES.keys()))
        except (SyntaxError, ArithmeticError, ValueError, TypeError, RecursionError) as exc:
            row["correction_hint"] = str(exc)
        rows.append(row)
    passed = sum(r["ok"] for r in rows)
    return dict(passed=passed, failed=len(rows)-passed, results=rows,
                scope="Synthetic checks only. Qube compatibility and investment performance untested.")
