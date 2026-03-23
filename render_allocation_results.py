from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


PROJECT_ROOT = Path("/Users/koroushemari/Documents/thesis")
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "python_allocation"
CHART_DIR = OUTPUT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

SCENARIO_ORDER = ["DAPS", "DiRe", "HWTP", "SWUC"]
COLORS = {
    "DAPS": "#b35c44",
    "DiRe": "#867d52",
    "HWTP": "#2f7f5f",
    "SWUC": "#455e7c",
}


def read_csv(path: Path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


scenario_summary = read_csv(OUTPUT_DIR / "scenario_summary.csv")
sanity_summary = read_csv(OUTPUT_DIR / "allocation_sanity.csv")
loss_summary = read_csv(OUTPUT_DIR / "loss_summary.csv")
loss_samples = read_csv(OUTPUT_DIR / "loss_distribution_samples.csv")
sensitivity_rows = read_csv(OUTPUT_DIR / "r_sensitivity_summary.csv")
sector_rows = read_csv(OUTPUT_DIR / "top_sector_allocations.csv")
region_rows = read_csv(OUTPUT_DIR / "top_region_allocations.csv")

scenario_summary.sort(key=lambda row: SCENARIO_ORDER.index(row["scenario"]))
sanity_summary.sort(key=lambda row: SCENARIO_ORDER.index(row["scenario"]))
loss_summary.sort(key=lambda row: SCENARIO_ORDER.index(row["scenario"]))
sensitivity_rows.sort(key=lambda row: (float(row["risk_free_rate"]), SCENARIO_ORDER.index(row["scenario"])))


def save_pd_chart():
    scenarios = [row["scenario"] for row in scenario_summary]
    mean_pd = np.array([float(row["mean_pd"]) for row in scenario_summary])
    weighted_pd = np.array([float(row["capital_weighted_pd"]) for row in scenario_summary])
    x = np.arange(len(scenarios))
    w = 0.34

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=180)
    ax.bar(x - w / 2, mean_pd, width=w, label="Portfolio mean PD", color="#9ca3af")
    ax.bar(x + w / 2, weighted_pd, width=w, label="Capital-weighted PD", color="#1f77b4")
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.set_ylabel("Probability of default")
    ax.set_title("Portfolio PD vs capital-weighted PD")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "pd_comparison.png", bbox_inches="tight")
    plt.close(fig)


def save_pd_reduction_chart():
    scenarios = [row["scenario"] for row in scenario_summary]
    mean_pd = np.array([float(row["mean_pd"]) for row in scenario_summary])
    weighted_pd = np.array([float(row["capital_weighted_pd"]) for row in scenario_summary])
    reduction = 100.0 * (mean_pd - weighted_pd) / mean_pd
    x = np.arange(len(scenarios))

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=180)
    ax.bar(x, reduction, color=[COLORS[s] for s in scenarios], width=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.set_ylabel("Reduction (%)")
    ax.set_title("How much safer the allocated capital is")
    ax.grid(axis="y", alpha=0.2)
    for i, value in enumerate(reduction):
        ax.text(i, value + 0.2, f"{value:.1f}%", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "pd_reduction.png", bbox_inches="tight")
    plt.close(fig)


def save_loss_distribution_chart():
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=180)
    axes = axes.flatten()

    summary_lookup = {row["scenario"]: row for row in loss_summary}
    for idx, scenario in enumerate(SCENARIO_ORDER):
        ax = axes[idx]
        losses = np.array([float(row["loss_pct"]) for row in loss_samples if row["scenario"] == scenario], dtype=float)
        stats = summary_lookup[scenario]
        ax.hist(losses, bins=60, density=True, color=COLORS[scenario], alpha=0.75)
        ax.axvline(float(stats["mean_loss_pct"]), color="black", linestyle="-", linewidth=1.4, label="Mean")
        ax.axvline(float(stats["var95_loss_pct"]), color="#8b0000", linestyle="--", linewidth=1.2, label="VaR 95%")
        ax.axvline(float(stats["es95_loss_pct"]), color="#4b0000", linestyle=":", linewidth=1.2, label="ES 95%")
        ax.set_title(scenario)
        ax.set_xlabel("Portfolio loss (% of allocated capital)")
        ax.set_ylabel("Density")
        ax.grid(axis="y", alpha=0.2)
        ax.text(
            0.98,
            0.96,
            f"Mean {float(stats['mean_loss_pct']):.1f}%\nVaR95 {float(stats['var95_loss_pct']):.1f}%\nES95 {float(stats['es95_loss_pct']):.1f}%",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=9,
            bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"},
        )
        if idx == 0:
            ax.legend(frameon=False, loc="upper left")

    fig.suptitle("Portfolio loss distribution by scenario", fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(CHART_DIR / "loss_distribution.png", bbox_inches="tight")
    plt.close(fig)


def save_loss_tail_chart():
    scenarios = [row["scenario"] for row in loss_summary]
    mean_loss = np.array([float(row["mean_loss_pct"]) for row in loss_summary])
    var95 = np.array([float(row["var95_loss_pct"]) for row in loss_summary])
    es95 = np.array([float(row["es95_loss_pct"]) for row in loss_summary])
    x = np.arange(len(scenarios))
    w = 0.25

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=180)
    ax.bar(x - w, mean_loss, width=w, label="Mean loss", color="#7c8794")
    ax.bar(x, var95, width=w, label="VaR 95%", color="#1f77b4")
    ax.bar(x + w, es95, width=w, label="Expected shortfall 95%", color="#d62728")
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.set_ylabel("Loss (% of allocated capital)")
    ax.set_title("Loss tail metrics by scenario")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "loss_tail_metrics.png", bbox_inches="tight")
    plt.close(fig)


def save_r_sensitivity_chart():
    if not sensitivity_rows:
        return

    rate_grid = sorted({float(row["risk_free_rate"]) for row in sensitivity_rows})
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), dpi=180)
    axes = axes.flatten()

    metrics = [
        ("capital_weighted_pd", "Capital-weighted PD"),
        ("mean_loss_pct", "Mean loss (% of capital)"),
        ("effective_obligors", "Effective number of firms"),
        ("top_20_capital_share", "Top 20 capital share"),
    ]

    for ax, (metric, title) in zip(axes, metrics):
        for scenario in SCENARIO_ORDER:
            rows = [row for row in sensitivity_rows if row["scenario"] == scenario]
            x = np.array([100.0 * float(row["risk_free_rate"]) for row in rows], dtype=float)
            y = np.array([float(row[metric]) for row in rows], dtype=float)
            if metric == "top_20_capital_share":
                y = 100.0 * y
            ax.plot(x, y, marker="o", linewidth=2, color=COLORS[scenario], label=scenario)
        ax.set_title(title)
        ax.set_xlabel("Risk-free rate r (%)")
        ax.grid(alpha=0.2)

    axes[0].set_ylabel("PD")
    axes[1].set_ylabel("Loss (%)")
    axes[2].set_ylabel("Count")
    axes[3].set_ylabel("Capital share (%)")
    axes[0].legend(frameon=False, ncol=2, loc="best")

    fig.suptitle("Sensitivity study with respect to r", fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(CHART_DIR / "r_sensitivity_overview.png", bbox_inches="tight")
    plt.close(fig)


def save_concentration_chart():
    scenarios = [row["scenario"] for row in sanity_summary]
    effective_obligors = np.array([float(row["effective_obligors"]) for row in sanity_summary])
    top_20_share = 100.0 * np.array([float(row["top_20_capital_share"]) for row in sanity_summary])
    x = np.arange(len(scenarios))

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=180)

    axes[0].bar(x, effective_obligors, color=[COLORS[s] for s in scenarios], width=0.6)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(scenarios)
    axes[0].set_ylabel("Effective number of firms")
    axes[0].set_title("How spread out the allocation is")
    axes[0].grid(axis="y", alpha=0.2)

    axes[1].bar(x, top_20_share, color=[COLORS[s] for s in scenarios], width=0.6)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(scenarios)
    axes[1].set_ylabel("Capital share (%)")
    axes[1].set_title("Capital absorbed by top 20 firms")
    axes[1].grid(axis="y", alpha=0.2)
    for i, value in enumerate(top_20_share):
        axes[1].text(i, value + 0.2, f"{value:.1f}%", ha="center", va="bottom", fontsize=9)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "allocation_concentration.png", bbox_inches="tight")
    plt.close(fig)


def save_top_allocations_chart():
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=180)
    axes = axes.flatten()

    for idx, scenario in enumerate(SCENARIO_ORDER):
        ax = axes[idx]
        rows = [row for row in sector_rows if row["scenario"] == scenario][:8]
        sectors = [row["sector"] for row in rows][::-1]
        capital = [float(row["total_capital"]) for row in rows][::-1]
        ax.barh(sectors, capital, color=COLORS[scenario])
        ax.set_title(scenario)
        ax.set_xlabel("Allocated capital")
        ax.grid(axis="x", alpha=0.2)
        ax.set_xlim(0, max(capital) + 1.5)
        for y, value in enumerate(capital):
            ax.text(value + 0.1, y, f"{value:.1f}", va="center", fontsize=9)

    fig.suptitle("Top allocated sectors by scenario", fontsize=15)
    fig.tight_layout(rect=[0.08, 0, 1, 0.97])
    fig.savefig(CHART_DIR / "top_sector_allocations.png", bbox_inches="tight")
    plt.close(fig)


def save_top_regions_chart():
    if not region_rows:
        return

    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=180)
    axes = axes.flatten()

    for idx, scenario in enumerate(SCENARIO_ORDER):
        ax = axes[idx]
        rows = [row for row in region_rows if row["scenario"] == scenario][:8]
        regions = [row["region"] for row in rows][::-1]
        capital = [float(row["total_capital"]) for row in rows][::-1]
        ax.barh(regions, capital, color=COLORS[scenario])
        ax.set_title(scenario)
        ax.set_xlabel("Allocated capital")
        ax.grid(axis="x", alpha=0.2)
        ax.set_xlim(0, max(capital) + 1.0)
        for y, value in enumerate(capital):
            ax.text(value + 0.05, y, f"{value:.1f}", va="center", fontsize=9)

    fig.suptitle("Top allocated regions by scenario", fontsize=15)
    fig.tight_layout(rect=[0.12, 0, 1, 0.97])
    fig.savefig(CHART_DIR / "top_region_allocations.png", bbox_inches="tight")
    plt.close(fig)


def save_budget_share_chart():
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=180)
    axes = axes.flatten()

    for idx, scenario in enumerate(SCENARIO_ORDER):
        ax = axes[idx]
        rows = [row for row in sector_rows if row["scenario"] == scenario][:10]
        sectors = [row["sector"] for row in rows][::-1]
        shares = [float(row["total_capital"]) for row in rows][::-1]
        ax.barh(sectors, shares, color=COLORS[scenario])
        ax.set_title(scenario)
        ax.set_xlabel("Share of total capital (%)")
        ax.grid(axis="x", alpha=0.2)
        ax.set_xlim(0, max(shares) + 2.0)
        for y, value in enumerate(shares):
            ax.text(value + 0.08, y, f"{value:.1f}%", va="center", fontsize=9)

    fig.suptitle("Allocation composition by scenario", fontsize=15)
    fig.tight_layout(rect=[0.08, 0, 1, 0.97])
    fig.savefig(CHART_DIR / "allocation_budget_share.png", bbox_inches="tight")
    plt.close(fig)


def save_allocation_heatmap():
    sector_totals = {}
    for row in sector_rows:
        sector_totals[row["sector"]] = sector_totals.get(row["sector"], 0.0) + float(row["total_capital"])
    top_sectors = [sector for sector, _ in sorted(sector_totals.items(), key=lambda item: (-item[1], item[0]))[:14]]

    matrix = np.zeros((len(top_sectors), len(SCENARIO_ORDER)))
    for i, sector in enumerate(top_sectors):
        for j, scenario in enumerate(SCENARIO_ORDER):
            for row in sector_rows:
                if row["scenario"] == scenario and row["sector"] == sector:
                    matrix[i, j] = float(row["total_capital"])
                    break

    fig, ax = plt.subplots(figsize=(8.5, 8), dpi=180)
    im = ax.imshow(matrix, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(np.arange(len(SCENARIO_ORDER)))
    ax.set_xticklabels(SCENARIO_ORDER)
    ax.set_yticks(np.arange(len(top_sectors)))
    ax.set_yticklabels(top_sectors)
    ax.set_title("Allocation heatmap by sector and scenario")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            value = matrix[i, j]
            if value > 0:
                ax.text(j, i, f"{value:.1f}", ha="center", va="center", fontsize=8, color="black")
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cbar.set_label("Allocated capital")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "allocation_heatmap.png", bbox_inches="tight")
    plt.close(fig)


def save_allocation_delta_heatmap():
    sector_totals = {}
    for row in sector_rows:
        sector_totals[row["sector"]] = sector_totals.get(row["sector"], 0.0) + float(row["total_capital"])
    top_sectors = [sector for sector, _ in sorted(sector_totals.items(), key=lambda item: (-item[1], item[0]))[:14]]

    matrix = np.zeros((len(top_sectors), len(SCENARIO_ORDER)))
    for i, sector in enumerate(top_sectors):
        for j, scenario in enumerate(SCENARIO_ORDER):
            for row in sector_rows:
                if row["scenario"] == scenario and row["sector"] == sector:
                    matrix[i, j] = float(row["total_capital"])
                    break

    centered = matrix - matrix.mean(axis=1, keepdims=True)
    limit = float(np.max(np.abs(centered))) if centered.size else 1.0
    if limit == 0.0:
        limit = 1.0

    fig, ax = plt.subplots(figsize=(8.5, 8), dpi=180)
    im = ax.imshow(centered, cmap="RdBu_r", aspect="auto", vmin=-limit, vmax=limit)
    ax.set_xticks(np.arange(len(SCENARIO_ORDER)))
    ax.set_xticklabels(SCENARIO_ORDER)
    ax.set_yticks(np.arange(len(top_sectors)))
    ax.set_yticklabels(top_sectors)
    ax.set_title("Allocation deviation from sector average")
    for i in range(centered.shape[0]):
        for j in range(centered.shape[1]):
            value = centered[i, j]
            if abs(value) >= 0.3:
                ax.text(j, i, f"{value:+.1f}", ha="center", va="center", fontsize=8, color="black")
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cbar.set_label("Capital vs sector average")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "allocation_delta_heatmap.png", bbox_inches="tight")
    plt.close(fig)


def write_markdown_report():
    lines = []
    lines.append("# Allocation Results")
    lines.append("")
    lines.append(
        "Current scope: global NGFS aggregation, 2027 snapshot, rescaled firm-level eta, 5,000-firm portfolio, "
        "and a nonlinear loss engine with regime-switch amplification."
    )
    lines.append("")
    lines.append("## Scenario summary")
    lines.append("")
    lines.append("| Scenario | Mean PD | Capital-weighted PD | Effective obligors | Top 20 capital share | Top allocated sector | Top allocated region |")
    lines.append("|---|---:|---:|---:|---:|---|---|")
    for row in scenario_summary:
        lines.append(
            f"| {row['scenario']} | {float(row['mean_pd']):.6f} | {float(row['capital_weighted_pd']):.6f} | "
            f"{float(row['effective_obligors']):.1f} | {100.0 * float(row['top_20_capital_share']):.1f}% | "
            f"{row['top_allocated_sector']} | {row.get('top_allocated_region', '')} |"
        )

    lines.append("")
    lines.append("## Allocation sanity")
    lines.append("")
    lines.append("| Scenario | Budget OK | Cap OK | Score/allocation corr | PD/allocation corr |")
    lines.append("|---|---|---|---:|---:|")
    for row in sanity_summary:
        lines.append(
            f"| {row['scenario']} | {row['total_capital_ok']} | {row['cap_constraint_ok']} | "
            f"{float(row['score_allocation_corr']):.3f} | {float(row['pd_allocation_corr']):.3f} |"
        )

    lines.append("")
    lines.append("## Loss Distribution")
    lines.append("")
    lines.append("| Scenario | Mean loss | VaR 95% | VaR 99% | ES 95% | ES 99% |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for row in loss_summary:
        lines.append(
            f"| {row['scenario']} | {float(row['mean_loss_pct']):.2f}% | {float(row['var95_loss_pct']):.2f}% | "
            f"{float(row['var99_loss_pct']):.2f}% | {float(row['es95_loss_pct']):.2f}% | {float(row['es99_loss_pct']):.2f}% |"
        )

    if sensitivity_rows:
        lines.append("")
        lines.append("## Sensitivity To r")
        lines.append("")
        lines.append("| r | Scenario | Capital-weighted PD | Mean loss | Effective obligors | Top 20 share | Top sector |")
        lines.append("|---:|---|---:|---:|---:|---:|---|")
        for row in sensitivity_rows:
            lines.append(
                f"| {100.0 * float(row['risk_free_rate']):.1f}% | {row['scenario']} | {float(row['capital_weighted_pd']):.6f} | "
                f"{float(row['mean_loss_pct']):.2f}% | {float(row['effective_obligors']):.1f} | "
                f"{100.0 * float(row['top_20_capital_share']):.2f}% | {row['top_allocated_sector']} |"
            )

    for scenario in SCENARIO_ORDER:
        lines.append("")
        lines.append(f"## Top sectors: {scenario}")
        lines.append("")
        lines.append("| Sector | Total capital | Avg PD | Avg score |")
        lines.append("|---|---:|---:|---:|")
        for row in [row for row in sector_rows if row["scenario"] == scenario][:10]:
            lines.append(
                f"| {row['sector']} | {float(row['total_capital']):.3f} | {float(row['avg_pd']):.6f} | {float(row['avg_score']):.6f} |"
            )

    if region_rows:
        for scenario in SCENARIO_ORDER:
            lines.append("")
            lines.append(f"## Top regions: {scenario}")
            lines.append("")
            lines.append("| Region | Total capital | Avg PD | Avg score |")
            lines.append("|---|---:|---:|---:|")
            for row in [row for row in region_rows if row["scenario"] == scenario][:10]:
                lines.append(
                    f"| {row['region']} | {float(row['total_capital']):.3f} | {float(row['avg_pd']):.6f} | {float(row['avg_score']):.6f} |"
                )

    (OUTPUT_DIR / "results_overview.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


save_pd_chart()
save_pd_reduction_chart()
save_loss_distribution_chart()
save_loss_tail_chart()
save_r_sensitivity_chart()
save_concentration_chart()
save_top_allocations_chart()
save_top_regions_chart()
save_budget_share_chart()
save_allocation_heatmap()
save_allocation_delta_heatmap()
write_markdown_report()

print("Wrote charts to", CHART_DIR)
print("Wrote markdown report to", OUTPUT_DIR / "results_overview.md")
