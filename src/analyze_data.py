"""Analyse the cleaned Syracuse vacant-property dataset.

Analyses
--------
1. Descriptive summary metrics.
2. Vacant properties by ZIP code.
3. Vacant properties by neighbourhood (top 15).
4. Property type breakdown (Residential / Commercial).
5. VPR registration status (Unregistered / Valid / Expired).
6. VPR plan type distribution (Plan A / B / C).
7. VPR registration tier (Year 1–4+, Terminated, Due).
8. Spatial scatter coloured by VPR status.
9. Neighbourhood × VPR-status heatmap.
10. ZIP-code concentration curve.
11. Chi-square test: neighbourhood × VPR status.
12. Temporal trend of VPR completions.

Run:
    python src/analyze_data.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

try:
    from .utils import FIGURES_DIR, REPORTS_DIR, ensure_directories, load_processed_data
except ImportError:
    from utils import FIGURES_DIR, REPORTS_DIR, ensure_directories, load_processed_data

# ── House style ──────────────────────────────────────────────────────────────
STATUS_COLORS = {
    "Unregistered": "#e74c3c",
    "Expired": "#f39c12",
    "Valid": "#2ecc71",
}
PALETTE = {
    "primary": "#2c3e50",
    "secondary": "#7f8c8d",
    "accent": "#3498db",
    "residential": "#e74c3c",
    "commercial": "#3498db",
}

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "#fafafa",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
})


# ═══════════════════════════════════════════════════════════════════════════
# 1. Summary metrics
# ═══════════════════════════════════════════════════════════════════════════

def compute_summary_metrics(df: pd.DataFrame) -> dict:
    n = len(df)
    unreg = df[df["vpr_status"] == "Unregistered"]
    valid = df[df["vpr_status"] == "Valid"]
    expired = df[df["vpr_status"] == "Expired"]

    top_zip = df.groupby("zip_code").size().sort_values(ascending=False)
    top_hood = df.groupby("neighborhood").size().sort_values(ascending=False)

    return {
        "total_properties": int(n),
        "residential": int((df["property_type"] == "Residential").sum()),
        "commercial": int((df["property_type"] == "Commercial").sum()),
        "vpr_unregistered": int(len(unreg)),
        "vpr_unregistered_pct": round(len(unreg) / n * 100, 1),
        "vpr_valid": int(len(valid)),
        "vpr_expired": int(len(expired)),
        "has_vpr_total": int(df["has_vpr"].sum()),
        "unique_zip_codes": int(df["zip_code"].nunique()),
        "unique_neighborhoods": int(df["neighborhood"].dropna().nunique()),
        "zip_most_vacant": str(top_zip.index[0]),
        "zip_most_vacant_count": int(top_zip.iloc[0]),
        "neighborhood_most_vacant": str(top_hood.index[0]),
        "neighborhood_most_vacant_count": int(top_hood.iloc[0]),
    }


# ═══════════════════════════════════════════════════════════════════════════
# 2. Vacant properties by ZIP
# ═══════════════════════════════════════════════════════════════════════════

def chart_by_zip(df: pd.DataFrame) -> Path:
    by_zip = df.groupby("zip_code").size().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(by_zip.index.astype(str), by_zip.values,
                  color=PALETTE["primary"], edgecolor="white", linewidth=0.5)
    ax.bar_label(bars, padding=3, fontsize=10, fontweight="bold")
    ax.set_title("Vacant Properties by ZIP Code")
    ax.set_xlabel("ZIP Code")
    ax.set_ylabel("Number of Properties")
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    fig.tight_layout()
    path = FIGURES_DIR / "vacant_by_zip.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 3. Vacant properties by neighbourhood (top 15)
# ═══════════════════════════════════════════════════════════════════════════

def chart_by_neighborhood(df: pd.DataFrame) -> Path:
    top = (
        df.groupby("neighborhood")
        .size()
        .sort_values(ascending=True)
        .tail(15)
    )

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(top.index, top.values, color=PALETTE["primary"],
                   edgecolor="white", linewidth=0.5)
    ax.bar_label(bars, padding=3, fontsize=10, fontweight="bold")
    ax.set_title("Top 15 Neighbourhoods by Vacant Property Count")
    ax.set_xlabel("Number of Vacant Properties")
    fig.tight_layout()
    path = FIGURES_DIR / "vacant_by_neighborhood.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 4. Property type breakdown
# ═══════════════════════════════════════════════════════════════════════════

def chart_property_type(df: pd.DataFrame) -> Path:
    counts = df["property_type"].value_counts()
    colors = [PALETTE.get(c.lower(), PALETTE["accent"]) for c in counts.index]

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct="%1.1f%%",
        colors=colors, startangle=90, textprops={"fontsize": 12}
    )
    for t in autotexts:
        t.set_fontweight("bold")
    ax.set_title("Vacant Properties — Residential vs. Commercial")
    fig.tight_layout()
    path = FIGURES_DIR / "property_type_split.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 5. VPR registration status
# ═══════════════════════════════════════════════════════════════════════════

def chart_vpr_status(df: pd.DataFrame) -> Path:
    order = ["Unregistered", "Expired", "Valid"]
    counts = df["vpr_status"].value_counts().reindex(order, fill_value=0)
    colors = [STATUS_COLORS.get(s, "#999") for s in order]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(counts.index, counts.values, color=colors,
                  edgecolor="white", linewidth=0.8)
    ax.bar_label(bars, padding=3, fontsize=12, fontweight="bold")
    ax.set_title("VPR Registration Status of Vacant Properties")
    ax.set_ylabel("Number of Properties")
    fig.tight_layout()
    path = FIGURES_DIR / "vpr_status.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 6. VPR plan type distribution
# ═══════════════════════════════════════════════════════════════════════════

def chart_vpr_plan(df: pd.DataFrame) -> Path:
    plans = df["vpr_plan"].dropna().value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(plans.index, plans.values, color=PALETTE["accent"],
                   edgecolor="white", linewidth=0.5)
    ax.bar_label(bars, padding=3, fontsize=10, fontweight="bold")
    ax.set_title("VPR Certification Plan Distribution")
    ax.set_xlabel("Number of Properties")
    fig.tight_layout()
    path = FIGURES_DIR / "vpr_plan_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 7. VPR tier distribution
# ═══════════════════════════════════════════════════════════════════════════

def chart_vpr_tier(df: pd.DataFrame) -> Path:
    has_vpr = df[df["vpr_tier"] != "None"]
    tier_order = ["Year 1", "Year 2", "Year 3", "Year 4+", "Terminated", "Due"]
    counts = has_vpr["vpr_tier"].value_counts().reindex(tier_order, fill_value=0)

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ["#27ae60", "#2ecc71", "#82e0aa", "#f7dc6f", "#e74c3c", "#95a5a6"]
    bars = ax.bar(counts.index, counts.values, color=colors[:len(counts)],
                  edgecolor="white", linewidth=0.5)
    ax.bar_label(bars, padding=3, fontsize=10, fontweight="bold")
    ax.set_title("VPR Registration by Year Tier (among registered properties)")
    ax.set_ylabel("Number of Properties")
    fig.tight_layout()
    path = FIGURES_DIR / "vpr_tier_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 8. Spatial scatter by VPR status
# ═══════════════════════════════════════════════════════════════════════════

def chart_spatial_scatter(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 9))

    for status in ["Unregistered", "Expired", "Valid"]:
        sub = df[df["vpr_status"] == status]
        ax.scatter(sub["longitude"], sub["latitude"],
                   c=STATUS_COLORS.get(status, "#999"),
                   alpha=0.45, s=14, label=f"{status} ({len(sub)})",
                   zorder=3 if status == "Unregistered" else 2)

    ax.set_title("Spatial Distribution of Vacant Properties in Syracuse")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.legend(title="VPR Status", loc="upper left", fontsize=9)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.2)
    fig.tight_layout()
    path = FIGURES_DIR / "spatial_scatter.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 9. Neighbourhood × VPR-status heatmap (unregistered rate)
# ═══════════════════════════════════════════════════════════════════════════

def chart_noncompliance_heatmap(df: pd.DataFrame) -> Path:
    top_hoods = df["neighborhood"].value_counts().head(12).index
    sub = df[df["neighborhood"].isin(top_hoods)]

    ct_total = sub.groupby("neighborhood").size()
    ct_unreg = sub[sub["vpr_status"] == "Unregistered"].groupby("neighborhood").size()
    rate = (ct_unreg / ct_total * 100).reindex(top_hoods).fillna(0).round(1)
    rate = rate.sort_values()

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.YlOrRd(rate.values / 100)
    bars = ax.barh(rate.index, rate.values, color=colors,
                   edgecolor="white", linewidth=0.5)
    for bar, val in zip(bars, rate.values):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f"{val:.0f}%", va="center", fontsize=10, fontweight="bold")
    ax.set_title("VPR Non-Compliance Rate by Neighbourhood (Top 12)")
    ax.set_xlabel("% of Vacant Properties Without VPR Registration")
    ax.set_xlim(0, 105)
    fig.tight_layout()
    path = FIGURES_DIR / "noncompliance_by_neighborhood.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 10. Concentration curve by ZIP
# ═══════════════════════════════════════════════════════════════════════════

def chart_concentration_curve(df: pd.DataFrame) -> Path:
    by_zip = df.groupby("zip_code").size().sort_values(ascending=False)
    cum = by_zip.cumsum() / by_zip.sum() * 100
    x = range(1, len(cum) + 1)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(list(x), cum.values, marker="o", color=PALETTE["primary"], linewidth=2)
    ax.axhline(80, linestyle="--", color=PALETTE["secondary"], alpha=0.6,
               label="80% threshold")
    ax.fill_between(list(x), cum.values, alpha=0.08, color=PALETTE["primary"])
    ax.set_xticks(list(x))
    ax.set_xticklabels(by_zip.index.astype(str), rotation=45, ha="right")
    ax.set_title("Cumulative Share of Vacant Properties by ZIP Code")
    ax.set_xlabel("ZIP Code (ranked)")
    ax.set_ylabel("Cumulative %")
    ax.legend()
    fig.tight_layout()
    path = FIGURES_DIR / "concentration_curve.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 11. Temporal trend of VPR completions
# ═══════════════════════════════════════════════════════════════════════════

def chart_vpr_completions_timeline(df: pd.DataFrame) -> Path:
    has_date = df.dropna(subset=["completion_date"]).copy()
    monthly = has_date.groupby("completion_month").size().sort_index()

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(range(len(monthly)), monthly.values, color=PALETTE["accent"],
           edgecolor="white", linewidth=0.3)
    ticks = list(range(0, len(monthly), max(1, len(monthly) // 8)))
    ax.set_xticks(ticks)
    ax.set_xticklabels([monthly.index[i] for i in ticks], rotation=45, ha="right")
    ax.set_title("Monthly VPR Completion Activity")
    ax.set_xlabel("Month")
    ax.set_ylabel("VPR Certifications Issued")
    fig.tight_layout()
    path = FIGURES_DIR / "vpr_completions_timeline.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ═══════════════════════════════════════════════════════════════════════════
# 12. Chi-square test: neighbourhood × VPR status
# ═══════════════════════════════════════════════════════════════════════════

def chi_square_neighborhood_vpr(df: pd.DataFrame) -> dict:
    sub = df.dropna(subset=["neighborhood"])
    ct = pd.crosstab(sub["neighborhood"], sub["vpr_status"])
    chi2, p, dof, expected = chi2_contingency(ct)
    return {
        "chi2": round(float(chi2), 3),
        "p_value": round(float(p), 6),
        "degrees_of_freedom": int(dof),
        "significant_at_05": bool(p < 0.05),
    }


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════

def _default(obj):
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def run_all() -> dict:
    ensure_directories()
    df = load_processed_data()

    print("  Computing summary metrics …")
    metrics = compute_summary_metrics(df)
    chi = chi_square_neighborhood_vpr(df)
    metrics["chi_square_test"] = chi

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "summary_metrics.json").write_text(
        json.dumps(metrics, indent=2, default=_default)
    )

    print("  Generating charts …")
    charts: list[str] = []
    for fn in [
        chart_by_zip,
        chart_by_neighborhood,
        chart_property_type,
        chart_vpr_status,
        chart_vpr_plan,
        chart_vpr_tier,
        chart_spatial_scatter,
        chart_noncompliance_heatmap,
        chart_concentration_curve,
        chart_vpr_completions_timeline,
    ]:
        p = fn(df)
        charts.append(str(p))
        print(f"    ✓ {p.name}")

    print(f"\n  ✓ Saved {len(charts)} charts and summary_metrics.json\n")
    return metrics


if __name__ == "__main__":
    run_all()
