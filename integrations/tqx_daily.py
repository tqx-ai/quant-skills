"""Optional local tqx-data adapter. Network access requires an explicit flag."""
import argparse
import json
from pathlib import Path

import pandas as pd

REQUIRED = "date symbol open high low close volume".split()


def download(client, market, symbols, start, end):
    method = {"us": client.get_us_daily, "hk": client.get_hk_daily}[market]
    return method(symbol=symbols, start_date=start, end_date=end, fields=REQUIRED + ["vwap"])


def prepare(frame):
    df = frame.copy()
    df.columns = [str(c).strip().lower() for c in frame.columns]
    if not df.columns.is_unique:
        raise ValueError("Duplicate field names")
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if df.empty or df[REQUIRED].isna().any().any():
        raise ValueError("No usable daily panel or missing core fields")
    df = df[REQUIRED + [c for c in ("amount", "vwap") if c in df]].copy()
    df["date"] = pd.to_datetime(df.date.astype(str), errors="raise").dt.strftime("%Y%m%d")
    df["symbol"] = df.symbol.astype(str).str.strip()
    if df.duplicated(["date", "symbol"]).any():
        raise ValueError("Duplicate daily observation")
    return df.sort_values(["date", "symbol"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--csv", type=Path)
    source.add_argument("--fetch", choices=["us", "hk"])
    parser.add_argument("--symbols", nargs="+")
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.csv:
        # Preserve leading zeroes even when the source uses uppercase labels.
        raw = pd.read_csv(args.csv, dtype=str)
    else:
        if not all((args.symbols, args.start, args.end)):
            parser.error("--fetch requires --symbols, --start and --end")
        import tqx_data
        tqx_data.init()
        raw = download(tqx_data, args.fetch, args.symbols, args.start, args.end)
    df = prepare(raw)
    args.out.mkdir(parents=True, exist_ok=False)
    df.to_csv(args.out / "daily.csv", index=False)
    config = {"market_data_csv_path": "daily.csv", "n_jobs": 1,
              "alpha_names": ["alpha158:alpha158.ma.p5"], "show_progress": False}
    (args.out / "config.json").write_text(json.dumps(config, indent=2)+"\n")
    print(f"Prepared {len(df)} rows across {df.symbol.nunique()} symbols. Check adjustments before use.")


if __name__ == "__main__":
    main()
