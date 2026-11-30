"""Analyze verified daily index closes and simple hypothetical portfolios."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from finance_lab.history import INDEXES, acquire
from v1_validation.risk import recovery, summarize

INITIAL = 200_000


def risk(values):
    result = summarize(values)
    result["recovery_needed"] = recovery(result["max_drawdown"])
    return result


def track(series, cost=0.0, rebalance=False):
    """Mark to close. Rebalance at each pre-set month transition after valuing the old holdings."""
    days = [row[0] for row in series[0]["prices"]]
    observations = [[row[1] for row in item["prices"]] for item in series]
    weights = [INITIAL / len(series)] * len(series)
    values = [float(INITIAL)]
    for i in range(1, len(days)):
        weights = [value * (prices[i] / prices[i - 1])
                   for value, prices in zip(weights, observations)]
        nav = sum(weights)
        if rebalance and days[i][:7] != days[i - 1][:7] and i > 1:
            target = nav / len(weights)
            notional = sum(abs(value - target) for value in weights)
            nav -= notional * cost
            weights = [nav / len(weights)] * len(weights)
        values.append(nav)
    return values


def monthly(days, values):
    return [[day, round(values[i], 2)] for i, day in enumerate(days)
            if i == 0 or i == len(days) - 1 or day[:7] != days[i + 1][:7]]


def report(series):
    days = [row[0] for row in series[0]["prices"]]
    indexes = []
    for item in series:
        values = [row[1] for row in item["prices"]]
        indexes.append({
            "symbol": item["symbol"], "name": item["name"], **risk(values),
            "monthly": monthly(days, [100 * value / values[0] for value in values]),
            "end_close": values[-1],
        })
    portfolio = []
    for key, fee, rebalance in (("持有", 0, False), ("月度再平衡", 0, True),
                                ("月度再平衡 · 10 基点", 0.001, True),
                                ("月度再平衡 · 30 基点", 0.003, True)):
        values = track(series, fee, rebalance)
        portfolio.append({"name": key, **risk(values), "end_value": round(values[-1], 2),
                          "monthly": monthly(days, values)})
    return {"start": days[0], "end": days[-1], "sessions": len(days) - 1,
            "row_count": len(days) * len(series), "initial": INITIAL, "indexes": indexes,
            "portfolio": portfolio, "provenance": [
                {key: value for key, value in item.items() if key != "prices"} for item in series
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New private output directory")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as executor:
        series = list(executor.map(acquire, INDEXES))
    summary = report(series)
    args.output.mkdir(parents=True)
    for name, data in (("observations.json", series), ("report.json", summary)):
        with (args.output / name).open("x", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2, allow_nan=False)
    print(f"{summary['row_count']} observations verified, {summary['sessions']} sessions per index")


if __name__ == "__main__":
    main()
