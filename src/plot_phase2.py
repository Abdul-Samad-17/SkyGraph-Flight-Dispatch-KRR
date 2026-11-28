"""Export measured test ranking metrics and selected-model learning curves."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data_access import ROOT


def main():
    data = json.loads((ROOT / "Results/phase2_embedding_results.json").read_text(encoding="utf-8"))
    output = ROOT / "Visualization"
    output.mkdir(exist_ok=True)
    summary = data["summary"]
    labels = list(summary)
    means = [summary[k]["MRR"]["mean"] for k in labels]
    std = [summary[k]["MRR"]["std"] for k in labels]
    fig, ax = plt.subplots(figsize=(9.5, 5.0), layout="constrained")
    colors = ["#1867a5" if k.startswith("TransE") else "#7c8998" for k in labels]
    ax.barh(labels, means, xerr=std, color=colors, capsize=4)
    ax.invert_yaxis()
    ax.set(xlabel="Filtered test MRR (higher is better)", xlim=(0, 0.7),
           title=f"Airport link recovery across {len(data['runs'])} fixed splits")
    for i, value in enumerate(means):
        ax.text(value + std[i] + .012, i, f"{value:.3f}", va="center", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=.18)
    fig.savefig(output / "phase2_ranking.png", dpi=160)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.5, 4.8), layout="constrained")
    for run in data["runs"]:
        ax.plot([v["epoch"] for v in run["loss"]], [v["mean_hinge_loss"] for v in run["loss"]],
                label=f"seed {run['seed']}, dim {run['selected_config']['dim']}")
    ax.set(xlabel="Training epoch", ylabel="Mean sampled margin loss",
           title="Selected TransE models on training triples")
    ax.legend()
    ax.grid(alpha=.18)
    fig.savefig(output / "phase2_learning_curves.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
