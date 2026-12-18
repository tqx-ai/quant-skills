from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pandas as pd

from .alpha_compute import compute_alpha_methods, default_alpha_n_jobs


NATIVE_DIRECTORY = Path(__file__).resolve().parent / "alpha158_native"
KNOWN_MARKET_COLUMNS = ("open", "high", "low", "close", "volume", "vwap")
_REGISTRY: dict[str, dict[str, Any]] | None = None


class Alpha158Error(RuntimeError):
    """Raised when an Alpha158 factor cannot be evaluated."""


def _load_native_module(path: Path) -> ModuleType:
    module_name = f"_skill_alpha158_native_{path.stem}"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise Alpha158Error(f"cannot load native module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(module_name, None)
        raise
    return module


def _formula_columns(formula: str) -> tuple[str, ...]:
    lower_formula = formula.lower()
    return tuple(
        column
        for column in KNOWN_MARKET_COLUMNS
        if re.search(rf"\b{re.escape(column)}\b", lower_formula)
    )


def _build_registry() -> dict[str, dict[str, Any]]:
    registry: dict[str, dict[str, Any]] = {}
    native_files = sorted(NATIVE_DIRECTORY.glob("*.py"))
    if not native_files:
        raise Alpha158Error(f"no Alpha158 modules found under {NATIVE_DIRECTORY}")

    for path in native_files:
        module = _load_native_module(path)
        specs = getattr(module, "FACTOR_SPECS", None)
        if not isinstance(specs, dict) or not specs:
            raise Alpha158Error(f"{path.name} does not define FACTOR_SPECS")
        for native_name, factor_spec in specs.items():
            function = factor_spec.get("function")
            if not callable(function):
                raise Alpha158Error(f"{path.name}:{native_name} has no callable function")
            local_name = str(factor_spec.get("alpha158_name", native_name)).lower()
            formula = str(factor_spec.get("formula", ""))
            required_columns = _formula_columns(formula)
            if not required_columns:
                raise Alpha158Error(f"cannot infer fields for {path.name}:{native_name}")
            variants = factor_spec.get("variants") or {"base": {}}
            for variant_name, parameters in variants.items():
                factor_id = f"alpha158.{local_name}.{str(variant_name).lower()}"
                if factor_id in registry:
                    raise Alpha158Error(f"duplicate factor ID: {factor_id}")
                registry[factor_id] = {
                    "function": function,
                    "parameters": dict(parameters),
                    "required_columns": required_columns,
                    "formula": formula,
                    "source_file": path.name,
                }
    return registry


def _registry() -> dict[str, dict[str, Any]]:
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = _build_registry()
    return _REGISTRY


def normalize_alpha158_names(alpha_names=None) -> list[str]:
    available = _registry()
    if alpha_names is None:
        return sorted(available)
    if isinstance(alpha_names, str):
        if alpha_names.strip().lower() in {"all", "*"}:
            return sorted(available)
        alpha_names = [alpha_names]

    normalized: list[str] = []
    for raw_name in alpha_names:
        name = str(raw_name).strip().lower()
        if not name:
            continue
        if name.startswith("alpha158:"):
            name = name.split(":", 1)[1]
        if not name.startswith("alpha158."):
            name = f"alpha158.{name}"
        if name not in available:
            raise ValueError(f"Unsupported Alpha158 factor: {raw_name!r}")
        if name not in normalized:
            normalized.append(name)
    if not normalized:
        raise ValueError("alpha_names must contain at least one Alpha158 factor.")
    return normalized


def list_alpha158_names() -> tuple[str, ...]:
    return tuple(sorted(_registry()))


class Alpha158Engine:
    """Evaluate each native Alpha158 function independently per symbol."""

    def __init__(self, matrices: dict[str, pd.DataFrame]) -> None:
        self.matrices = matrices
        self.dates = pd.Index(matrices["close"].index.astype(str), name="date")
        self.symbols = pd.Index(matrices["close"].columns.astype(str), name="symbol")

    def _symbol_frame(self, symbol: str, columns: tuple[str, ...]) -> pd.DataFrame:
        frame = {}
        for column in columns:
            matrix = self.matrices.get(column)
            if matrix is None:
                raise Alpha158Error(f"market field {column!r} is unavailable")
            frame[column] = matrix.reindex(index=self.dates, columns=[symbol]).iloc[:, 0].to_numpy()
        return pd.DataFrame(frame)

    def compute(self, factor_id: str) -> pd.DataFrame:
        definition = _registry()[factor_id]
        values = pd.DataFrame(np.nan, index=self.dates, columns=self.symbols, dtype="float64")
        for symbol in self.symbols:
            symbol_text = str(symbol)
            native_input = self._symbol_frame(symbol_text, definition["required_columns"])
            try:
                result = definition["function"](native_input, **definition["parameters"])
            except Exception as exc:
                raise Alpha158Error(f"{factor_id} failed for symbol {symbol_text}: {exc}") from exc
            if not isinstance(result, pd.DataFrame) or "signal" not in result.columns:
                raise Alpha158Error(f"{factor_id} must return a DataFrame with a signal column")
            if len(result) != len(native_input):
                raise Alpha158Error(f"{factor_id} returned {len(result)} rows, expected {len(native_input)}")
            signal = pd.to_numeric(result["signal"], errors="coerce")
            invalid = result["signal"].notna() & signal.isna()
            if invalid.any():
                raise Alpha158Error(f"{factor_id} returned non-numeric signal values")
            values.loc[:, symbol_text] = signal.to_numpy(dtype=float)
        return values


def compute_all_alpha158(
    matrices: dict[str, pd.DataFrame],
    alpha_names=None,
    *,
    n_jobs: int | None = None,
    show_progress: bool = True,
) -> dict[str, pd.DataFrame]:
    names = normalize_alpha158_names(alpha_names)
    engine = Alpha158Engine(matrices)
    return compute_alpha_methods(
        names=names,
        method_getter=lambda name: lambda: engine.compute(name),
        n_jobs=default_alpha_n_jobs() if n_jobs in (None, "") else n_jobs,
        show_progress=show_progress,
        label="Alpha158",
    )
