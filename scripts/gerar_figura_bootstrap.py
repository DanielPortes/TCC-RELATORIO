"""Histograma das diferenças de MAE do bootstrap em blocos no teste final (Capítulo 5).

Gera ``figuras/bootstrap_diferencas_teste_final.pdf`` (e o ``.png``) com dois painéis:
(a) LSTM direta − XGBoost e (b) regressão Ridge − XGBoost, no mesmo sentido da Tabela ``tab:pareado_holdout``
(diferença positiva: o XGBoost erra menos).

O procedimento é o do ``scripts/thesis/analyze.py`` (``pairwise_table``), reaproveitado do código do protocolo:
erros somados por instante de emissão e médios entre as sementes (``seed_mean_origin_table``), blocos
circulares de 168 h (``circular_block_indices``), 2.000 reamostragens e semente 0. As mesmas reamostragens
são refeitas aqui para obter as 2.000 diferenças; o script confere que a estimativa e o IC de 95% são
idênticos aos de ``paired_block_bootstrap``, que gera a tabela.

O código do protocolo fica no repositório ``TCC-wsl`` (``origin/master`` ou a branch ``revisao-luciana4``);
por padrão é lido do worktree dessa branch. Para outro local, defina ``THESIS_CODE_DIR``.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TCC_WSL = ROOT.parent / "TCC-wsl"
# Cópia da branch `revisao-luciana4` do repositório TCC (a que tem `scripts/thesis/`); defina THESIS_CODE_DIR se ela não for o checkout padrão.
CODE_DIR = Path(os.environ.get("THESIS_CODE_DIR", TCC_WSL))
os.environ.setdefault("THESIS_OUTPUT_DIR", str(TCC_WSL / "runtime/reports/thesis_protocol"))
sys.path.insert(0, str(CODE_DIR))

from scripts.thesis import analyze as A  # noqa: E402
from src.evaluation import stats as S  # noqa: E402

FIG_DIR = ROOT / "figuras"
REFERENCE = A.BEST_REFERENCE  # xgboost__absolute
PANELS = [("(a) LSTM direta − XGBoost", "lstm_direct__huber"), ("(b) Regressão Ridge − XGBoost", "ridge")]
N_BOOT, BLOCK_LEN, SEED = 2000, 168, 0  # os mesmos de pairwise_table (configs/thesis_protocol.yaml)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.facecolor": "white",
    "pdf.fonttype": 42,
})


def bootstrap_differences(table_a, table_b) -> tuple[np.ndarray, S.BootstrapResult]:
    """As 2.000 diferenças MAE(A) − MAE(B), refeitas com as mesmas reamostragens de ``paired_block_bootstrap``."""
    official = S.paired_block_bootstrap(table_a, table_b, metric="mae", n_boot=N_BOOT, block_len=BLOCK_LEN, seed=SEED)
    common = table_a.index.intersection(table_b.index)
    a, b = table_a.loc[common], table_b.loc[common]
    idx = S.circular_block_indices(len(common), BLOCK_LEN, N_BOOT, np.random.default_rng(SEED))

    def boot(t):
        return t["abs_sum"].to_numpy()[idx].sum(1) / t["n"].to_numpy()[idx].sum(1)

    diff = boot(a) - boot(b)
    lo, hi = np.quantile(diff, 0.025), np.quantile(diff, 0.975)
    if not (np.isclose(lo, official.ci_low, atol=1e-12) and np.isclose(hi, official.ci_high, atol=1e-12)):
        raise RuntimeError("as reamostragens refeitas não reproduzem o IC de paired_block_bootstrap")
    return diff, official


def fmt(v: float) -> str:
    return f"{v:.3f}".replace(".", ",").replace("-", "−")


def main() -> None:
    periods = A.default_periods()
    holdout = dict(periods.items())["holdout"]
    store = A.RunStore(A.Path(os.environ["THESIS_OUTPUT_DIR"]) / "runs")
    ref_tab = A.seed_mean_origin_table(store, REFERENCE, holdout)

    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.9), gridspec_kw={"wspace": 0.28})
    for ax, (title, case) in zip(axes, PANELS):
        diff, res = bootstrap_differences(A.seed_mean_origin_table(store, case, holdout), ref_tab)
        print(f"{case}: Δ = {res.estimate:.4f}, IC 95% = [{res.ci_low:.4f}, {res.ci_high:.4f}], "
              f"n_origens = {res.n_units}, {A.verdict(res.ci_low, res.ci_high)}")
        ax.hist(diff, bins=30, color="#9DB4D8", edgecolor="white", linewidth=0.3)
        ax.axvspan(res.ci_low, res.ci_high, color="#0072B2", alpha=0.08, lw=0)
        for x in (res.ci_low, res.ci_high):
            ax.axvline(x, color="#0072B2", lw=1.3, ls="--")
        ax.axvline(0, color="#C44E52", lw=1.5)
        lo = min(diff.min(), 0.0)
        hi = max(diff.max(), 0.0)
        pad = 0.08 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
        ax.set_title(f"{title}\nIC de 95%: {fmt(res.ci_low)} a {fmt(res.ci_high)}", loc="left")
        ax.set_xlabel("Diferença de MAE (µg/m³)")
        ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=5))
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",").replace("-", "−")))
        ax.grid(axis="y", alpha=0.25)
    axes[0].set_ylabel("Reamostragens")
    handles = [plt.Rectangle((0, 0), 1, 1, color="#9DB4D8"), plt.Line2D([0], [0], color="#C44E52", lw=1.5),
               plt.Line2D([0], [0], color="#0072B2", lw=1.3, ls="--")]
    fig.legend(handles, ["2.000 reamostragens", "zero (sem diferença)", "limites do IC de 95%"],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.13))
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / "bootstrap_diferencas_teste_final.pdf", bbox_inches="tight", pad_inches=0.05)
    fig.savefig(FIG_DIR / "bootstrap_diferencas_teste_final.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


if __name__ == "__main__":
    main()
