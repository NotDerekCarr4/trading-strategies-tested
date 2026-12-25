"""Draw the two charts from the small summary tables in data/."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROSS = "#9aa5b1"
NET = "#c0392b"
SPY = "#2c3e50"
VAA = "#3b7dd8"


def orb_chart() -> None:
    d = pd.read_csv(ROOT / "data" / "orb_gap_scanner_yearly_R.csv")
    x = np.arange(len(d))
    w = 0.4
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    ax.bar(x - w / 2, d["avg_R_gross"], w, color=GROSS, label="Before costs")
    ax.bar(x + w / 2, d["avg_R_after_costs"], w, color=NET, label="After costs")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([str(y) + ("*" if y == 2026 else "") for y in d["year"]])
    ax.set_ylabel("Average result per trade (R)")
    ax.set_title("15-minute ORB on pre-market gappers: average result per trade by year")
    ax.legend(frameon=False, loc="lower left")
    ax.set_ylim(-0.8, 0.3)
    fig.text(
        0.01,
        0.01,
        "Long-only shares, intraday. R = profit or loss divided by the planned risk per trade. "
        "*2026 runs to Dec 11. Source: my backtest records.",
        fontsize=7.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / "charts" / "orb_yearly_r.png")
    plt.close(fig)


def vaa_chart() -> None:
    d = pd.read_csv(ROOT / "data" / "vaa_g4_vs_spy.csv")
    x = np.arange(len(d))
    w = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=150)
    b1 = ax.bar(x - w / 2, d["vaa_g4_cagr_pct"], w, color=VAA, label="VAA-G4")
    b2 = ax.bar(x + w / 2, d["spy_cagr_pct"], w, color=SPY, label="SPY")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.2,
                    f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(d["period"])
    ax.set_ylabel("Annual return (CAGR, %)")
    ax.set_ylim(0, 17)
    ax.set_title("VAA-G4 vs SPY, as tracked by Tactfolio")
    ax.legend(frameon=False, loc="upper left")
    fig.text(
        0.01,
        0.01,
        "Third-party hypothetical backtest after trading costs, prices through Dec 24, 2026. "
        "Source: tactfolio.com VAA page.",
        fontsize=7.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / "charts" / "vaa_g4_vs_spy.png")
    plt.close(fig)


if __name__ == "__main__":
    orb_chart()
    vaa_chart()
    print("wrote charts/orb_yearly_r.png and charts/vaa_g4_vs_spy.png")
