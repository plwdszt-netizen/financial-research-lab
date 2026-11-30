# 2024 historical index research

A fixed sample for education and reproducibility. Included indexes are SSE Composite (sh000001), SZSE Component (sz399001), and CSI 300 (sh000300). The 2023-12-29 close is the baseline for 2024 calendar-year price returns. Data are keyed by mainland China session dates. The study excludes dividends and is confined to three index series.

Run the following from the repository root, using Python 3.10 or newer.

```sh
python3 -m unittest finance_lab.test_research -v
python3 -m unittest discover -s v1_validation -v
python3 -m finance_lab.research --output /path/to/new/private-output
```

Acquisition reads a bounded historical window from Tencent Finance and Eastmoney. It compares every date with the calendar derived from the SSE and SZSE holiday notices, and every close across providers with a tolerance of 0.01 index points. The JSON records effective query URLs, retrieval timestamps, response SHA-256 values and external references. An unavailable source or a material discrepancy stops the run.

The report applies the existing risk functions to daily closes. Maximum drawdown is the positive peak-to-trough loss. Daily volatility is the sample standard deviation of simple daily returns. It compares a fixed hypothetical allocation with equal-weight rebalancing after the close on the first session of each month. Cost scenarios charge 0, 10 or 30 basis points on combined purchase and sale amounts. The initial allocation and any exit are excluded from the cost calculation. The model excludes instrument tracking error and slippage.

The web source is in `finance_lab/web`. Serve it over HTTP next to a generated `report.json` in an authorized environment. The report is a fixed validated snapshot. Raw provider observations and generated reports stay out of this public repository. Existing workbench tables store private data. A separate source release is needed for any wider redistribution. No dependencies on broker access or scheduled jobs.
