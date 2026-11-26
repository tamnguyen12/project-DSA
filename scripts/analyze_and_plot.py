import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DIST_LABELS = {
    "random": "Random",
    "sorted": "Sorted",
    "reverse": "Reverse-sorted",
    "nearly_sorted": "Nearly sorted",
    "duplicates": "Many duplicates",
}

DIST_COLORS = {
    "random": "#1f77b4",
    "sorted": "#2ca02c",
    "reverse": "#d62728",
    "nearly_sorted": "#ff7f0e",
    "duplicates": "#9467bd",
}


def thong_ke(df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        df.groupby(["size", "distribution", "cutoff"])["time_ms"]
        .agg(
            trials="count",
            mean_ms="mean",
            std_ms="std",
            median_ms="median",
            min_ms="min",
            max_ms="max",
        )
        .reset_index()
    )
    grouped["ci95_ms"] = 1.96 * grouped["std_ms"] / np.sqrt(grouped["trials"])

    base = grouped[grouped["cutoff"] == 1][["size", "distribution", "mean_ms"]].rename(
        columns={"mean_ms": "baseline_ms"}
    )
    grouped = grouped.merge(base, on=["size", "distribution"], how="left")
    grouped["improvement_pct"] = (
        (grouped["baseline_ms"] - grouped["mean_ms"]) / grouped["baseline_ms"] * 100.0
    )
    return grouped


def tim_tot_nhat(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (size, dist), df_n in summary.groupby(["size", "distribution"]):
        best_row = df_n.loc[df_n["mean_ms"].idxmin()]
        c1 = df_n[df_n["cutoff"] == 1].iloc[0]
        c7 = df_n[df_n["cutoff"] == 7].iloc[0]
        c10 = df_n[df_n["cutoff"] == 10].iloc[0]
        rows.append(
            {
                "size": int(size),
                "distribution": dist,
                "best_cutoff": int(best_row["cutoff"]),
                "best_mean_ms": round(best_row["mean_ms"], 3),
                "best_std_ms": round(best_row["std_ms"], 3),
                "cutoff1_mean_ms": round(c1["mean_ms"], 3),
                "cutoff7_mean_ms": round(c7["mean_ms"], 3),
                "cutoff10_mean_ms": round(c10["mean_ms"], 3),
                "improvement_vs_c1_pct": round(best_row["improvement_pct"], 2),
            }
        )
    return pd.DataFrame(rows).sort_values(["size", "distribution"])


def plot_n1000000_random(summary: pd.DataFrame, out_dir: str) -> None:
    df_n = summary[(summary["size"] == 1_000_000) & (summary["distribution"] == "random")]
    if df_n.empty:
        return
    best_row = df_n.loc[df_n["mean_ms"].idxmin()]

    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    ax.plot(df_n["cutoff"], df_n["mean_ms"], marker="o", linewidth=2, color="#1f77b4", label="Mean runtime")
    ax.fill_between(
        df_n["cutoff"],
        df_n["mean_ms"] - df_n["ci95_ms"],
        df_n["mean_ms"] + df_n["ci95_ms"],
        alpha=0.2,
        color="#1f77b4",
        label="95% CI",
    )

    ax.axvline(7, color="#7f7f7f", linestyle="--", linewidth=1.3, label="CUTOFF = 7 (old textbook)")
    ax.axvline(10, color="#ff7f0e", linestyle="--", linewidth=1.3, label="CUTOFF = 10 (new textbook)")
    ax.scatter(
        [best_row["cutoff"]],
        [best_row["mean_ms"]],
        color="#d62728",
        s=90,
        zorder=5,
        label=f"Observed best: CUTOFF = {int(best_row['cutoff'])} ({best_row['mean_ms']:.2f} ms)",
    )

    ax.set_title("Mergesort Runtime vs. CUTOFF (N = 1,000,000, Random)", fontsize=13, fontweight="bold")
    ax.set_xlabel("CUTOFF (Insertion sort threshold)", fontsize=11)
    ax.set_ylabel("Mean Execution Time (ms)", fontsize=11)
    ax.set_xticks(df_n["cutoff"].tolist())
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(frameon=True, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "cutoff_vs_time_N1000000_random.png"))
    plt.close(fig)


def plot_distributions(summary: pd.DataFrame, size: int, out_dir: str) -> None:
    df_n = summary[summary["size"] == size]
    if df_n.empty:
        return

    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5), dpi=150)
    axes_flat = axes.flatten()

    for idx, dist in enumerate(["random", "sorted", "reverse", "nearly_sorted", "duplicates"]):
        ax = axes_flat[idx]
        df_loai = df_n[df_n["distribution"] == dist]
        best_row = df_loai.loc[df_loai["mean_ms"].idxmin()]
        color = DIST_COLORS[dist]

        ax.plot(df_loai["cutoff"], df_loai["mean_ms"], marker="o", markersize=4, linewidth=1.8, color=color)
        ax.fill_between(
            df_loai["cutoff"],
            df_loai["mean_ms"] - df_loai["ci95_ms"],
            df_loai["mean_ms"] + df_loai["ci95_ms"],
            alpha=0.18,
            color=color,
        )
        ax.axvline(7, color="#7f7f7f", linestyle="--", linewidth=1)
        ax.axvline(10, color="#ff7f0e", linestyle="--", linewidth=1)
        ax.scatter([best_row["cutoff"]], [best_row["mean_ms"]], color="black", s=45, zorder=5)
        ax.set_title(
            f"{DIST_LABELS[dist]} (best={int(best_row['cutoff'])}, {best_row['mean_ms']:.2f} ms)",
            fontsize=10.5,
            fontweight="bold",
        )
        ax.set_xlabel("CUTOFF", fontsize=9)
        ax.set_ylabel("Mean Time (ms)", fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.5)

    axes_flat[5].axis("off")
    axes_flat[5].text(
        0.1,
        0.65,
        f"N = {size:,}\n\n"
        "Dashed gray: CUTOFF = 7\n"
        "Dashed orange: CUTOFF = 10\n"
        "Black dot: Observed optimum\n"
        "Shaded band: 95% CI",
        fontsize=10.5,
        va="top",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#f7f7f7", edgecolor="#cccccc"),
    )

    fig.suptitle(f"Mergesort CUTOFF Performance Across Input Distributions (N = {size:,})", fontsize=13.5, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(os.path.join(out_dir, f"cutoff_distributions_N{size}.png"))
    plt.close(fig)


def plot_scaling_normalized(summary: pd.DataFrame, out_dir: str) -> None:
    df_rand = summary[summary["distribution"] == "random"]
    if df_rand.empty:
        return

    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    for size, marker, color in [(10_000, "s", "#2ca02c"), (100_000, "^", "#ff7f0e"), (1_000_000, "o", "#1f77b4")]:
        df_n = df_rand[df_rand["size"] == size].copy()
        if df_n.empty:
            continue
        base_ms = df_n[df_n["cutoff"] == 1]["mean_ms"].iloc[0]
        df_n["rel_time"] = df_n["mean_ms"] / base_ms
        ax.plot(df_n["cutoff"], df_n["rel_time"], marker=marker, linewidth=2, color=color, label=f"N = {size:,}")

    ax.axhline(1.0, color="gray", linestyle=":", linewidth=1.2, label="Baseline (CUTOFF = 1)")
    ax.axvline(7, color="#7f7f7f", linestyle="--", linewidth=1.2, label="CUTOFF = 7")
    ax.axvline(10, color="#d62728", linestyle="--", linewidth=1.2, label="CUTOFF = 10")
    ax.set_title("Normalized Runtime Relative to CUTOFF = 1 (Random Arrays)", fontsize=13, fontweight="bold")
    ax.set_xlabel("CUTOFF", fontsize=11)
    ax.set_ylabel("Relative Time (Time / Time_cutoff=1)", fontsize=11)
    ax.set_xticks(sorted(df_rand["cutoff"].unique().tolist()))
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(frameon=True, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "scaling_normalized_random.png"))
    plt.close(fig)


def plot_operation_counts(ops: pd.DataFrame, out_dir: str) -> None:
    if ops.empty:
        return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=150)

    for dist in ["random", "sorted", "reverse"]:
        df_loai = ops[ops["distribution"] == dist]
        color = DIST_COLORS[dist]
        ax1.plot(df_loai["cutoff"], df_loai["compares"] / 1e6, marker="o", markersize=3.5, linewidth=1.8, color=color, label=DIST_LABELS[dist])
        ax2.plot(df_loai["cutoff"], df_loai["array_accesses"] / 1e6, marker="o", markersize=3.5, linewidth=1.8, color=color, label=DIST_LABELS[dist])

    ax1.axvline(7, color="#7f7f7f", linestyle="--", linewidth=1)
    ax1.axvline(10, color="#ff7f0e", linestyle="--", linewidth=1)
    ax1.set_title("Comparisons vs. CUTOFF (N = 100,000)", fontsize=11.5, fontweight="bold")
    ax1.set_xlabel("CUTOFF", fontsize=10)
    ax1.set_ylabel("Comparisons (millions)", fontsize=10)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(fontsize=9)

    ax2.axvline(7, color="#7f7f7f", linestyle="--", linewidth=1)
    ax2.axvline(10, color="#ff7f0e", linestyle="--", linewidth=1)
    ax2.set_title("Array Accesses vs. CUTOFF (N = 100,000)", fontsize=11.5, fontweight="bold")
    ax2.set_xlabel("CUTOFF", fontsize=10)
    ax2.set_ylabel("Array Accesses (millions)", fontsize=10)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(fontsize=9)

    fig.suptitle("Trade-off: Fewer Merge Passes vs. Insertion Sort Work", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(out_dir, "operation_counts_N100000.png"))
    plt.close(fig)


def main() -> None:
    os.makedirs("figures", exist_ok=True)
    timing_df = pd.read_csv("results/timing_results.csv")
    ops_df = pd.read_csv("results/operation_counts.csv")

    summary = thong_ke(timing_df)
    summary.to_csv("results/summary_stats.csv", index=False)

    best_df = tim_tot_nhat(summary)
    best_df.to_csv("results/best_cutoffs.csv", index=False)

    print("=== Best CUTOFF Summary ===")
    print(best_df.to_string(index=False))

    plot_n1000000_random(summary, "figures")
    plot_distributions(summary, 100_000, "figures")
    plot_distributions(summary, 1_000_000, "figures")
    plot_scaling_normalized(summary, "figures")
    plot_operation_counts(ops_df, "figures")
    print("\nSaved summary CSVs to results/ and charts to figures/")


if __name__ == "__main__":
    main()
