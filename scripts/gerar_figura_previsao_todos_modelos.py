"""Previsões de todos os modelos no teste final inteiro, agregadas por dia (Apêndice).

Gera em ``figuras/``:

* ``previsao_todos_modelos_treinados.pdf`` (e ``.png``): os sete modelos treinados;
* ``previsao_todos_modelos_ingenuos.pdf`` (e ``.png``): as cinco previsões ingênuas.

Uma linha por modelo e duas colunas: média diária (o modelo acompanha o nível?) e máximo diário (alcança os
picos?). O eixo x é o teste final inteiro (2021 a 2023), dia a dia.

Regras, as mesmas da figura por ano (``gerar_figura_previsao_por_ano.py``) e da tabela
``tab:previsao_picos_por_modelo`` (gerada pelo ``analyze.py``, com as mesmas funções):

* previsões no horizonte 24 (emitidas 24 h antes da hora prevista); XGBoost e redes, média das sementes;
  regressão Ridge e previsões ingênuas, execução única (semente 0), porque não dependem de semente;
* todos os modelos nas MESMAS horas (medidas e com previsão dos 12 casos) e nos MESMOS dias (com pelo menos
  12 dessas horas); o observado e as previsões são agregados exatamente sobre essas horas;
* o título traz o MAE horário no horizonte 24 nessas horas, no teste final inteiro (o mesmo da tabela).

O código do protocolo fica no repositório ``TCC-wsl`` (worktree da branch ``revisao-luciana4`` por padrão;
``THESIS_CODE_DIR`` troca o local).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TCC_WSL = ROOT.parent / "TCC-wsl"
# Cópia da branch `revisao-luciana4` do repositório TCC (a que tem `scripts/thesis/`); defina THESIS_CODE_DIR se ela não for o checkout padrão.
CODE_DIR = Path(os.environ.get("THESIS_CODE_DIR", TCC_WSL))
os.environ.setdefault("THESIS_OUTPUT_DIR", str(TCC_WSL / "runtime/reports/thesis_protocol"))
sys.path.insert(0, str(CODE_DIR))

from scripts.thesis import analyze as A  # noqa: E402

FIG_DIR = ROOT / "figuras"
TRAINED = [  # caso, nome curto (a legenda da figura diz qual perda cada modelo usa)
    ("lstm_direct__huber", "LSTM direta"), ("lstm_recursive__huber", "LSTM recursiva"),
    ("seq2seq_basic__huber", "Seq2Seq básico"), ("seq2seq_attention__huber", "Seq2Seq com atenção"),
    ("seq2seq_attention_new__huber", "Seq2Seq com atenção por faixas"), ("xgboost__absolute", "XGBoost"),
    ("ridge", "Regressão Ridge"),
]
NAIVE = [("naive_persistence", "Persistência"), ("naive_seasonal_24", "Sazonal de 24 h"),
         ("naive_seasonal_48", "Sazonal de 48 h"), ("naive_ma_6h", "Média móvel de 6 h"),
         ("naive_ma_24h", "Média móvel de 24 h")]
# As previsões ingênuas usam uma só cor, que não é a de nenhum modelo treinado (em cinza, elas se confundiam
# com a série observada e com as faixas de dias sem medição).
NAIVE_COLOR = "#999933"
START, END = pd.Timestamp("2021-01-01"), pd.Timestamp("2024-01-01")
GAP_COLOR = "#E6E6E6"

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.facecolor": "white",
                     "pdf.fonttype": 42})


def fmt(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def style(case: str) -> tuple[str, float]:
    """Cor e opacidade do modelo: as cores da figura de erro por horizonte, exceto a da LSTM direta, que lá é
    preta e aqui se confundiria com o observado; nesta figura ela é marrom-escura (#8C510A)."""
    if case == "lstm_direct__huber":
        return "#8C510A", 0.9
    if case in A.MODEL_STYLES:
        return A.MODEL_STYLES[case][0], 0.9
    return NAIVE_COLOR, 0.9


def shade(ax: plt.Axes, days: pd.DatetimeIndex, present: pd.DatetimeIndex) -> None:
    missing = days.difference(present)
    if len(missing) == 0:
        return
    breaks = np.flatnonzero(np.diff(missing.asi8) > pd.Timedelta(days=1).value)
    starts = np.r_[0, breaks + 1]
    ends = np.r_[breaks, len(missing) - 1]
    for s, e in zip(starts, ends):
        ax.axvspan(missing[s], missing[e] + pd.Timedelta(days=1), color=GAP_COLOR, lw=0, zorder=0)


def draw(models: list[tuple[str, str]], mean_d: pd.DataFrame, max_d: pd.DataFrame, mae: dict[str, float],
         path_stem: str, height: float) -> None:
    days = pd.date_range(START, END - pd.Timedelta(days=1), freq="D")
    # eixo y comum por coluna, nas duas figuras: 0 ao maior valor (observado ou de qualquer modelo), com 6% de folga;
    # nas previsões ingênuas a média diária prevista passa da observada (cópias defasadas dos picos)
    tops = (float(mean_d.max().max()) * 1.06, float(max_d.max().max()) * 1.06)
    fig, axes = plt.subplots(len(models), 2, figsize=(6.3, height), sharex=True,
                             gridspec_kw={"hspace": 0.62, "wspace": 0.17})
    for row, (case, name) in enumerate(models):
        color, alpha = style(case)
        for col, data in enumerate((mean_d, max_d)):
            ax = axes[row, col]
            d = data.reindex(days)
            shade(ax, days, data.index)
            if col == 1:
                ax.axhline(A.PEAK_THRESHOLD, color="#555555", lw=0.7, ls=":", zorder=1)
            # previsão em cor, embaixo; observado em preto e fino, por cima, para que a previsão não o cubra
            ax.plot(days, d[case].to_numpy(), color=color, alpha=alpha, lw=1.9, zorder=2)
            ax.plot(days, d["obs"].to_numpy(), color="black", lw=0.4, zorder=3)
            ax.set_xlim(START, END)
            ax.set_ylim(0, tops[col])
            ax.grid(axis="y", alpha=0.25)
            ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in (2021, 2022, 2023, 2024)])
            ax.set_xticklabels(["2021", "2022", "2023", ""])
            if col == 0:
                ax.set_ylabel("µg/m³", fontsize=8)
        # o título ocupa a linha inteira, a partir do painel da esquerda
        axes[row, 0].set_title(f"{name} (MAE no horizonte 24 = {fmt(mae[case])} µg/m³)", loc="left", fontsize=8)
    for col, header in enumerate(("Média diária", "Máximo diário")):
        axes[0, col].annotate(header, xy=(0.5, 1.0), xycoords="axes fraction", xytext=(0, 16), textcoords="offset points",
                              ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    all_naive = all(case.startswith("naive") for case, _ in models)
    handles = [plt.Line2D([0], [0], color="black", lw=0.8),
               plt.Line2D([0], [0], color=NAIVE_COLOR if all_naive else "#7F7F7F", lw=2.2),
               plt.Line2D([0], [0], color="#555555", lw=0.8, ls=":"),
               plt.Rectangle((0, 0), 1, 1, color=GAP_COLOR)]
    labels = ["Observado", "Previsão do modelo do painel (horizonte 24)", "35 µg/m³",
              f"dias com menos de {A.DAILY_MIN_HOURS} h medidas"]
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.subplots_adjust(top=1 - 0.75 / height, bottom=0.03, left=0.08, right=0.99)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{path_stem}.pdf", bbox_inches="tight", pad_inches=0.04)
    fig.savefig(FIG_DIR / f"{path_stem}.png", dpi=200, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def main() -> None:
    store = A.RunStore(Path(os.environ["THESIS_OUTPUT_DIR"]) / "runs")
    holdout = dict(A.default_periods().items())["holdout"]
    cases = [c for c, _ in TRAINED + NAIVE]
    h24 = A.h24_forecasts(store, cases, holdout)
    mean_d, max_d = A.daily_aggregates(h24)
    mae = {c: float((h24[c] - h24["obs"]).abs().mean()) for c in cases}
    peaks = A.forecast_peaks_table(h24)

    print(f"horas comuns: {len(h24)}; dias com pelo menos {A.DAILY_MIN_HOURS} h: {len(mean_d)} "
          f"(de {(END - START).days}); dias com máximo observado ≥ 35: {int((max_d['obs'] >= 35).sum())}")
    print(peaks[["model", "mae_h24", "dias_35", "max_2021", "max_2022", "max_2023"]].round(3).to_string(index=False))
    for case, name in TRAINED + NAIVE:  # números para as frases do apêndice
        lvl = (mean_d[case] - mean_d["obs"]).abs().mean()
        print(f"{name}: |erro| médio da média diária = {lvl:.2f}; corr. das médias diárias = "
              f"{mean_d[case].corr(mean_d['obs']):.3f}; maior máximo diário previsto = {max_d[case].max():.1f}")

    draw(TRAINED, mean_d, max_d, mae, "previsao_todos_modelos_treinados", 8.2)
    draw(NAIVE, mean_d, max_d, mae, "previsao_todos_modelos_ingenuos", 6.2)


if __name__ == "__main__":
    main()
