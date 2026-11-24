"""Previsões no teste final em três trechos de nove dias (Capítulo 5).

Gera ``figuras/previsao_semanas_teste_final.pdf`` (e o ``.png`` correspondente) a partir das previsões
salvas pelo protocolo (``TCC-wsl/runtime/reports/thesis_protocol/runs``), sem retreinar nada.

Em cada trecho aparecem:

* o PM2,5 observado, só nas horas medidas (as horas sem medição ficam em branco, com fundo cinza);
* a previsão do XGBoost (média das quatro sementes) e a da regressão Ridge (uma execução, semente 0, porque o
  seu ajuste não depende de semente), os dois modelos de menor MAE, em empate estatístico no teste final.
  A Ridge é tracejada, porque em boa parte do tempo fica sobre o XGBoost.

A visão de previsão é a mesma para os dois modelos e os três trechos: a previsão emitida 24 horas antes
(horizonte 24), isto é, o valor previsto para a hora t na janela emitida em t − 24 h.

Trechos (escolhidos com os critérios abaixo, no teste final de 2021 a 2023):

* típico: 04/06 a 12/06/2021, semana sem lacunas relevantes, sem hora de pico e com MAE do XGBoost no
  horizonte 24 igual ao do teste final inteiro (2,88 µg/m³);
* episódio de pico: 11/09 a 19/09/2021, em torno do maior valor horário do teste final (101 µg/m³, em 16/09/2021);
* logo após uma lacuna longa: 15/11 a 23/11/2022, fim da maior lacuna do teste final (538 h, de 25/10 a 16/11/2022).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT.parent / "TCC-wsl" / "runtime" / "reports" / "thesis_protocol"
RUNS = PROTOCOL / "runs"
DATASET = PROTOCOL / "datasets" / "clean_pm10_decoder_proxy.parquet"
FIG_DIR = ROOT / "figuras"

HORIZON = 24
FINAL_TEST_START = pd.Timestamp("2021-01-01 00:00:00")
MODELS = {  # caso do protocolo -> (rótulo, cor, espessura, traço); as mesmas cores da figura por ano
    "xgboost__absolute": ("XGBoost", "#0072B2", 1.4, "-"),
    "ridge": ("Regressão Ridge", "#882E72", 1.2, (0, (4, 1.5))),
}
STRETCHES = [  # (título, início, fim exclusivo, acrescentar as datas do trecho ao título)
    ("(a) Trecho típico", "2021-06-04", "2021-06-13", True),
    ("(b) Episódio de pico", "2021-09-11", "2021-09-20", True),
    # aqui as datas da lacuna já ocupam o título; as do trecho (15/11 a 23/11/2022) estão no eixo
    ("(c) Após a maior lacuna do teste final (25/10 a 16/11/2022)", "2022-11-15", "2022-11-24", False),
]
PEAK = 35.0

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 10,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.facecolor": "white",
    "pdf.fonttype": 42,  # fontes TrueType embutidas (texto selecionável no PDF)
})


def observed_series() -> pd.Series:
    """PM2,5 horário só nas horas medidas (NaN nas horas imputadas)."""
    df = pd.read_parquet(DATASET, columns=["Data e Hora", "PM2.5", "PM2.5__miss"])
    df["Data e Hora"] = pd.to_datetime(df["Data e Hora"])
    df = df.sort_values("Data e Hora").set_index("Data e Hora")
    return df["PM2.5"].where(df["PM2.5__miss"] == 0)


def seed_mean_forecast(case: str, horizon: int = HORIZON) -> pd.Series:
    """Previsão média das sementes para cada hora-alvo, num horizonte fixo, no teste final."""
    preds = []
    for path in sorted((RUNS / case).glob("seed_*/test_predictions_window_level.csv.gz")):
        df = pd.read_csv(path, parse_dates=["datetime"], usecols=["datetime", "horizon_step", "y_pred"])
        df = df[(df["horizon_step"] == horizon) & (df["datetime"] >= FINAL_TEST_START)]
        preds.append(df.set_index("datetime")["y_pred"].rename(path.parent.name))
    if not preds:
        raise FileNotFoundError(f"sem previsões para {case} em {RUNS}")
    return pd.concat(preds, axis=1).mean(axis=1).sort_index()


def shade_gaps(ax: plt.Axes, obs: pd.Series, min_hours: int = 1) -> None:
    """Fundo cinza nas horas sem medição (meia hora para cada lado de cada hora ausente).

    ``min_hours`` sombreia só as lacunas com pelo menos esse número de horas seguidas (as linhas se
    interrompem em todas as lacunas de qualquer forma).
    """
    miss = obs.isna().to_numpy()
    if not miss.any():
        return
    idx = obs.index
    starts = np.flatnonzero(miss & ~np.r_[False, miss[:-1]])
    ends = np.flatnonzero(miss & ~np.r_[miss[1:], False])
    for s, e in zip(starts, ends):
        if e - s + 1 < min_hours:
            continue
        ax.axvspan(idx[s] - pd.Timedelta(minutes=30), idx[e] + pd.Timedelta(minutes=30),
                   color="#E6E6E6", lw=0, zorder=0)


def main() -> None:
    obs_all = observed_series()
    forecasts = {case: seed_mean_forecast(case) for case in MODELS}

    fig, axes = plt.subplots(len(STRETCHES), 1, figsize=(6.3, 7.4), gridspec_kw={"hspace": 0.55})
    for ax, (title, start, end, with_dates) in zip(axes, STRETCHES):
        lo, hi = pd.Timestamp(start), pd.Timestamp(end)
        obs = obs_all[(obs_all.index >= lo) & (obs_all.index < hi)]
        grid = obs.index  # grade horária completa (com NaN nas lacunas, que viram quebras nas linhas)
        shade_gaps(ax, obs)
        ax.axhline(PEAK, color="#555555", lw=0.8, ls=":", zorder=1)
        ax.plot(grid, obs.to_numpy(), color="black", lw=1.1, label="Observado", zorder=3)
        print(f"{title} ({start} a {end}):")
        for case, (label, color, lw, ls) in MODELS.items():
            pred = forecasts[case].reindex(grid)
            ax.plot(grid, pred.to_numpy(), color=color, lw=lw, ls=ls, label=f"{label} (horizonte 24)", zorder=4)
            both = obs.notna() & pred.notna()
            print(f"  {label}: MAE h24 = {float((pred[both] - obs[both]).abs().mean()):.2f} "
                  f"(n = {int(both.sum())}); máx. previsto = {float(pred.max()):.1f}")
        print(f"  observado: máx. = {float(obs.max()):.0f}, horas sem medição = {int(obs.isna().sum())}")
        dates = f": {lo:%d/%m} a {hi - pd.Timedelta(days=1):%d/%m/%Y}" if with_dates else ""
        ax.set_title(title + dates, loc="left")
        ax.set_xlim(lo, hi)
        ax.set_ylim(bottom=0)
        ax.set_ylabel("PM2,5 (µg/m³)")
        ax.xaxis.set_major_locator(mdates.DayLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
        ax.yaxis.set_major_locator(mticker.MaxNLocator(nbins=4, integer=True))
        ax.grid(axis="y", alpha=0.25)

    handles, labels = axes[0].get_legend_handles_labels()
    handles += [plt.Rectangle((0, 0), 1, 1, color="#E6E6E6"),
                plt.Line2D([0], [0], color="#555555", lw=0.8, ls=":")]
    labels += ["sem medição", "35 µg/m³"]
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.995))
    fig.subplots_adjust(top=0.88)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / "previsao_semanas_teste_final.pdf", bbox_inches="tight", pad_inches=0.05)
    fig.savefig(FIG_DIR / "previsao_semanas_teste_final.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


if __name__ == "__main__":
    main()
