"""Etapa 6 — figuras das extensões (SUS-dependência e ICSAP), no mesmo padrão de 04_figuras.py."""
from pathlib import Path
import json
import numpy as np
import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

H = Path(__file__).resolve().parent
D, R = H / "dados", H / "resultados"
F = H.parent / "artigo" / "figuras_v2"
mpl.rcParams.update({
    "font.family": "Noto Sans", "font.size": 8, "axes.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
    "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444", "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})
TINTA, FUNDO = "#222222", "#f1f1ef"
C_ICSAP, C_CTRL = "#b2182b", "#8c8c8c"

s = gpd.read_file(D / "setores_extensoes.gpkg")
u = gpd.read_file(D / "ubs.gpkg")
O = json.load(open(R / "resultados_extensoes.json"))
povo = s["pop"] > 0
contorno = s.dissolve()
fp = gpd.read_file(D / "mancha_habitada.gpkg")
sh = gpd.overlay(s[povo], fp, how="intersection", keep_geom_type=True)


def br(v, d=1):
    return f"{v:.{d}f}".replace(".", ",")


def rotulo(ax, t, x=0.0, y=1.0):
    ax.text(x, y, t, transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="top", color=TINTA)


def salvar(fig, nome):
    fig.savefig(F / f"{nome}.png"); fig.savefig(F / f"{nome}.pdf"); plt.close(fig); print("figura:", nome)


# --------------------------------------------- Fig. 8 SUS-dependência
fig = plt.figure(figsize=(7.0, 3.6))
ax = fig.add_axes([0.0, 0.12, 0.50, 0.88])
contorno.plot(ax=ax, color=FUNDO, lw=0); contorno.boundary.plot(ax=ax, color="#777", lw=0.45)
ax.set_axis_off(); ax.set_aspect("equal")
sh["pct_sus"] = 100 * (1 - sh.p_plano)
bins = [0, 20, 35, 50, 65, 80, 101]
cores = ["#f7fcf5", "#c7e9c0", "#a1d99b", "#41ab5d", "#238b45", "#00441b"]
sh.plot(ax=ax, column="pct_sus", cmap=ListedColormap(cores), norm=BoundaryNorm(bins, 6), lw=0)
ax.scatter(u.geometry.x, u.geometry.y, s=3, color=TINTA, lw=0, zorder=5)
hs = [Patch(facecolor=c, label=l) for c, l in zip(cores, ["< 20", "20–35", "35–50", "50–65", "65–80", "> 80"])]
ax.legend(handles=hs, title="População estimada sem plano médico (%)", loc="upper center",
          bbox_to_anchor=(0.5, 0.0), ncol=6, fontsize=6.6, title_fontsize=7.2, handlelength=1.2, columnspacing=0.8)
rotulo(ax, "a")

b = fig.add_axes([0.60, 0.22, 0.39, 0.70])

# composição por quintil de quem está a > 2 km a pé: população total × SUS-dependente
import pandas as pd
s["quintil"] = 0
m = povo & s.renda_resp_media.notna()
o = np.argsort(s.renda_resp_media[m].to_numpy())
cw = np.cumsum(s["pop"][m].to_numpy()[o]) / s["pop"][m].sum()
qq = np.empty(m.sum(), int); qq[o] = np.clip(np.ceil(cw * 5 - 1e-9), 1, 5)
s.loc[m, "quintil"] = qq
longe = s.d_pe > 2
pt = np.array([s["pop"][longe & (s.quintil == k)].sum() for k in range(1, 6)])
ps = np.array([s["pop_sus"][longe & (s.quintil == k)].sum() for k in range(1, 6)])
x = np.arange(1, 6)
b.bar(x - 0.19, 100 * pt / pt.sum(), width=0.36, color="#bdbdbd", label="Toda a população")
b.bar(x + 0.19, 100 * ps / ps.sum(), width=0.36, color="#238b45", label="Só quem depende do SUS")
for xi, v1, v2 in zip(x, 100 * pt / pt.sum(), 100 * ps / ps.sum()):
    b.text(xi - 0.19, v1 + 0.8, br(v1, 0), ha="center", fontsize=6.3, color="#555")
    b.text(xi + 0.19, v2 + 0.8, br(v2, 0), ha="center", fontsize=6.3, color="#1d6b38")
b.set_xticks(x, ["Q1\nmais pobre", "Q2", "Q3", "Q4", "Q5\nmais rico"])
b.set_ylabel("Parcela de quem está a mais de 2 km (%)")
b.legend(fontsize=6.8, loc="upper left"); b.set_ylim(0, 52)
rotulo(b, "b", -0.25, 1.08)
salvar(fig, "fig8_sus_dependencia")

# --------------------------------------------- Fig. 9 ICSAP
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw={"wspace": 0.32})


def painel(ax, dados, rot, xlabel):
    x = np.arange(len(rot))
    for k, cor, nome, dx in [("icsap", C_ICSAP, "Internações sensíveis à APS (ICSAP)", -0.1),
                             ("controle", C_CTRL, "Outras internações clínicas (controle)", 0.1)]:
        v = np.array([dados[r][k]["RIP"] for r in dados]); lo = np.array([dados[r][k]["IC95"][0] for r in dados])
        hi = np.array([dados[r][k]["IC95"][1] for r in dados])
        ax.errorbar(x + dx, v, yerr=[v - lo, hi - v], fmt="o", ms=3.5, color=cor, elinewidth=0.9, capsize=0, label=nome)
    ax.axhline(1, color="#999", lw=0.6, ls="--", zorder=0)
    ax.set_xticks(x, rot); ax.set_xlabel(xlabel)
    ax.set_ylabel("Razão padronizada por idade\n(observado / esperado)")
    ax.set_ylim(0.65, 1.2)
    ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: br(v, 1)))


painel(axs[0], O["rip_distancia"], ["até 0,5", "0,5–1", "1–1,5", "1,5–2", "> 2"], "Distância a pé à UBS mais próxima (km)")
painel(axs[1], {str(k): v for k, v in O["rip_quintil"].items()}, ["Q1", "Q2", "Q3", "Q4", "Q5"], "Quintil de renda (Q1 = mais pobre)")
axs[0].legend(fontsize=6.6, loc="lower left")
rotulo(axs[0], "a", -0.25, 1.06); rotulo(axs[1], "b", -0.25, 1.06)
salvar(fig, "fig9_icsap")
