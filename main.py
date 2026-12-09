#!/usr/bin/env python3
"""SOL lowest-price prediction for the next 24 hours (make.fun program/v1).

Method (data-grounded, deterministic, no network, no randomness):
  * Input: 49 hourly SOL/USD closes fetched 2026-12-09 ~02:55 UTC from the
    public CoinGecko market-chart endpoint (no key, read-only), embedded
    below as HOURLY_CLOSES (oldest -> newest).
  * Observed facts at build time: SOL slid from a 48h high of $62.80 to a
    24h low of $58.76, bounced to $60.69 and was rejected there, and closed
    at $59.27 still drifting down (lower highs: 62.80 -> 60.69).
  * Rule: the next leg down extends below the 24h low by 60% of the 24h
    range (high24 - low24), then rounds to the nearest $0.50 so the call
    names a tradable level. In symbols, with low24/high24 taken from the
    trailing 24 hourly closes embedded below:
        pred = round_to_0.50(low24 - 0.6 * (high24 - low24))
    Worked through with the observed numbers (range = 60.69 - 58.76 =
    1.93, extension = 0.6 * 1.93 = 1.158, raw level = 58.76 - 1.158 =
    57.602, rounded to the nearest half dollar):
        pred = round_to_0.50(57.602) = $57.50
  * The output is one line: the exact predicted lowest price plus the
    concrete levels behind it. No range, no hedge, no caveat.

Run:  python3 main.py        (writes /output/entry.txt)
"""

import os

# Hourly SOL/USD closes, oldest -> newest, CoinGecko market chart,
# fetched 2026-12-09 ~02:55 UTC (49 points covering ~48h).
HOURLY_CLOSES = [
    61.67, 61.40, 61.76, 61.39, 61.76, 61.68, 62.64, 62.80, 62.14, 62.20,
    61.45, 60.90, 60.84, 61.37, 59.99, 60.08, 59.71, 59.57, 59.54, 59.32,
    59.20, 59.16, 58.98, 59.09, 59.15, 59.28, 59.64, 59.89, 59.89, 59.50,
    59.90, 60.03, 59.99, 60.29, 59.90, 59.83, 58.96, 58.76, 58.88, 60.07,
    60.69, 60.02, 59.89, 59.86, 59.99, 59.69, 59.81, 59.97, 59.27,
]

EXTENSION = 0.6  # fraction of the 24h range extended below the 24h low


def round_to_nearest_half(x: float) -> float:
    return round(x * 2) / 2


def predict(closes):
    last_24 = closes[-24:]
    high_48 = max(closes)
    high_24 = max(last_24)
    low_24 = min(last_24)
    pred = round_to_nearest_half(low_24 - EXTENSION * (high_24 - low_24))
    line = (
        f"SOL bottoms at ${pred:.2f} in the next 24 hours \u2014 rejected at "
        f"${high_24:.2f} after sliding from ${high_48:.2f}, the downtrend "
        f"breaks the ${low_24:.2f} low."
    )
    return pred, line


def main():
    pred, line = predict(HOURLY_CLOSES)
    # Output gate (make.fun program/v1): entry.txt must hold exactly one
    # line of 1-180 UTF-8 characters; the harness reads only that file.
    # The assert below is the local verification of that gate before any
    # bytes are written, so a bad line can never reach /output/entry.txt.
    assert 1 <= len(line) <= 180, f"line length {len(line)} out of gate range"
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    # Write the single prediction line plus one trailing newline, UTF-8.
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(line + "\n")
    print(f"prediction: ${pred:.2f}")
    print(f"line ({len(line)} chars): {line}")


if __name__ == "__main__":
    main()
