"""Teste final inteiro, por ano (2021, 2022 e 2023): observado, XGBoost e regressão Ridge (Capítulo 5).

Gera ``figuras/previsao_teste_final_por_ano.pdf`` (e o ``.png``) a partir das previsões salvas pelo protocolo,
sem retreinar nada. Reaproveita a leitura de ``gerar_figura_previsoes_teste.py``.

Os dados são horários, e três anos horários em largura de texto viram uma mancha em que não se distinguem as
curvas. Por isso a figura agrega por dia. Cada ano tem dois painéis:

* média diária: mostra se o modelo acompanha o nível da série ao longo do ano;
* máximo diário: mostra se o modelo alcança os picos, que são o que mais interessa para a saúde.

Para a comparação ser justa, cada dia só entra se tiver pelo menos ``MIN_HOURS`` horas medidas, e as três
séries (observado, XGBoost e Ridge) são agregadas exatamente sobre as mesmas horas medidas do dia. As previsões
são as do horizonte 24 (emitidas 24 h antes da hora prevista), a mesma visão da figura das semanas. O XGBoost é a
média das quatro sementes; a regressão Ridge tem uma única execução (semente 0), porque o seu ajuste não depende
de semente. O detalhe hora a hora está na figura das semanas.
"""
from __future__ import annotations

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

import gerar_figura_previsoes_teste as base

YEARS = (2021, 2022, 2023)
MIN_HOURS = 12  # horas medidas mínimas para o dia entrar
XGB = ("xgboost__absolute", "XGBoost", "#0072B2", 1.3, "-")
# Ordem de desenho, de baixo para cima: halo da regressão Ridge, XGBoost (azul) e, por cima, a série observada
# (preta e fina), para que as previsões não a cubram.
# A regressão Ridge é desenhada como um halo: linha larga e translúcida, por baixo do XGBoost.
# Onde as duas previsões coincidem, o halo envolve a linha azul por igual; onde a Ridge difere, o halo se
# desloca para cima ou para baixo da linha azul. Assim as duas aparecem mesmo quando quase se sobrepõem
# (diferença média de cerca de 0,7 µg/m³ na média diária, uma espessura de linha).
RIDGE = ("ridge", "Regressão Ridge", "#882E72", 3.6, "-")
RIDGE_ALPHA = 0.45
OBS_COLOR = "black"
OBS_LW = 0.55
MONTHS = ["jan.", "fev.", "mar.", "abr.", "maio", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."]


def fmt(v: float, places: int = 2) -> str:
    return f"{v:.{places}f}".replace(".", ",")


def daily(obs: pd.Series, preds: dict[str, pd.Series]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Média e máximo diários do observado e das previsões, sobre as mesmas horas medidas."""
    df = pd.DataFrame({"obs": obs, **{c: p.reindex(obs.index) for c, p in preds.items()}})
    df = df.dropna()  # só horas medidas em que existe previsão dos dois modelos
    g = df.groupby(df.index.normalize())
    ok = g["obs"].count() >= MIN_HOURS
    return g.mean()[ok], g.max()[ok]


def shade_missing_days(ax: plt.Axes, days: pd.DatetimeIndex, present: pd.DatetimeIndex) -> None:
    """Fundo cinza claro nos trechos de dias sem horas medidas suficientes."""
    missing = days.difference(present)
    if len(missing) == 0:
        return
    start = prev = missing[0]
    for d in list(missing[1:]) + [None]:
        if d is None or (d - prev).days > 1:
            ax.axvspan(start, prev + pd.Timedelta(days=1), color="#E6E6E6", lw=0, zorder=0)
            if d is not None:
                start = d
        prev = d if d is not None else prev


def main() -> None:
    obs_all = base.observed_series()
    preds = {case: base.seed_mean_forecast(case) for case, *_ in (XGB, RIDGE)}
    mean_d, max_d = daily(obs_all, preds)

    fig, axes = plt.subplots(2 * len(YEARS), 1, figsize=(6.3, 9.4), gridspec_kw={"hspace": 0.62})
    mean_top = float(mean_d["obs"].max())
    max_top = float(max_d["obs"].max())
    for k, year in enumerate(YEARS):
        lo, hi = pd.Timestamp(f"{year}-01-01"), pd.Timestamp(f"{year + 1}-01-01")
        days = pd.date_range(lo, hi - pd.Timedelta(days=1), freq="D")
        hourly = obs_all[(obs_all.index >= lo) & (obs_all.index < hi)]
        mae = {}
        for case, *_ in (XGB, RIDGE):
            pred = preds[case].reindex(hourly.index)
            ok = hourly.notna() & pred.notna()
            mae[case] = float((pred[ok] - hourly[ok]).abs().mean())
        for row, (data, kind) in enumerate(((mean_d, "média diária"), (max_d, "máximo diário"))):
            ax = axes[2 * k + row]
            d = data[(data.index >= lo) & (data.index < hi)].reindex(days)
            shade_missing_days(ax, days, d["obs"].dropna().index)
            if kind == "máximo diário":
                ax.axhline(base.PEAK, color="#555555", lw=0.8, ls=":", zorder=1)
            for case, label, color, lw, ls in (RIDGE, XGB):  # halo da Ridge por baixo, XGBoost no meio
                ax.plot(days, d[case].to_numpy(), color=color, lw=lw, ls=ls, label=label, solid_capstyle="butt",
                        alpha=RIDGE_ALPHA if case == RIDGE[0] else 1.0, zorder=3 if case == XGB[0] else 2)
            ax.plot(days, d["obs"].to_numpy(), color=OBS_COLOR, lw=OBS_LW, label="Observado", zorder=5)
            title = f"{year}: {kind}"
            if row == 0:
                title += f" (MAE horário do XGBoost no horizonte 24: {fmt(mae[XGB[0]])} µg/m³)"
            ax.set_title(title, loc="left", fontsize=9)
            ax.set_xlim(lo, hi)
            ax.set_ylim(0, (mean_top if row == 0 else max_top) * 1.06)
            ax.set_ylabel("PM2,5 (µg/m³)", fontsize=9)
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: MONTHS[mdates.num2date(v).month - 1]))
            ax.tick_params(labelsize=8.5)
            ax.grid(axis="y", alpha=0.25)

            # números para o texto do capítulo
            if kind == "média diária":
                print(f"{year} média diária: dias com dado = {int(d['obs'].notna().sum())}; observado máx. = "
                      f"{d['obs'].max():.1f}; XGBoost máx. = {d[XGB[0]].max():.1f}; Ridge máx. = {d[RIDGE[0]].max():.1f}; "
                      f"MAE horário XGBoost = {mae[XGB[0]]:.3f}, Ridge = {mae[RIDGE[0]]:.3f}")
            else:
                over = d["obs"] >= base.PEAK
                n = int(over.sum())
                print(f"{year} máximo diário: dias com máx. ≥ 35 = {n}; XGBoost chegou a 35 em "
                      f"{int((d[XGB[0]][over] >= base.PEAK).sum())} deles, Ridge em {int((d[RIDGE[0]][over] >= base.PEAK).sum())}; "
                      f"observado máx. = {d['obs'].max():.0f}; XGBoost máx. = {d[XGB[0]].max():.1f}; Ridge máx. = {d[RIDGE[0]].max():.1f}")

    handles = [plt.Line2D([0], [0], color=OBS_COLOR, lw=1.0),
               plt.Line2D([0], [0], color=XGB[2], lw=1.8),
               plt.Line2D([0], [0], color=RIDGE[2], lw=RIDGE[3] + 1.0, alpha=RIDGE_ALPHA),
               plt.Line2D([0], [0], color="#555555", lw=0.8, ls=":"),
               plt.Rectangle((0, 0), 1, 1, color="#E6E6E6")]
    labels = ["Observado", "XGBoost (horizonte 24)", "Regressão Ridge (horizonte 24)", "35 µg/m³ (só no máximo diário)",
              f"dias com menos de {MIN_HOURS} h medidas"]
    # duas colunas: com três, a legenda ficava mais larga que a figura e o recorte reduzia a fonte no texto
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.998),
               columnspacing=1.5)
    fig.subplots_adjust(top=0.9, bottom=0.04, left=0.1, right=0.985)
    base.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(base.FIG_DIR / "previsao_teste_final_por_ano.pdf", bbox_inches="tight", pad_inches=0.05)
    fig.savefig(base.FIG_DIR / "previsao_teste_final_por_ano.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


if __name__ == "__main__":
    main()
