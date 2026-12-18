# Source Boundary

Allowed inputs:

- User-provided long-form OHLCV market data CSV files.
- Optional user-provided benchmark CSV files for Alpha191 factors that require benchmark close/open data.
- Public JoinQuant factor documentation, public Microsoft Qlib Alpha158 source/docs, and user-authorized JoinQuant factor-value API comparisons used to correct the implementation.

Formula sources:

- Alpha101 and Alpha191: local migrated implementations based on JoinQuant formulas, corrected against user-authorized JoinQuant factor-value API comparisons.
- Alpha158: implementation follows Microsoft Qlib `Alpha158DL` in `qlib/contrib/data/loader.py`: 9 K-bar features, 4 price/VWAP features, and 29 rolling operators over 5 windows, yielding 158 stable IDs. Official reference: https://github.com/microsoft/qlib/blob/main/qlib/contrib/data/loader.py. This skill reimplements those expressions in bundled NumPy/Pandas modules and does not require Qlib at runtime.

Not included:

- Private market data that the user does not have rights to use.
- Proprietary JoinQuant API responses or credentials.
- Any investment advice, trading recommendation, or performance claim.
