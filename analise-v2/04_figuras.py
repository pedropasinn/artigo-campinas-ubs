"""Etapa 4 — figuras do artigo (v2).

Padrão visual:
- Noto Sans; sem título dentro da imagem (a legenda do artigo cumpre esse papel);
- mapas dasimétricos: cada setor é recortado à mancha habitada (células de 100 m
  com endereço residencial no CNEFE 2022), de modo que a cor aparece onde as
  pessoas moram e não em grandes glebas rurais vazias;
- classes discretas com rótulos em português e legenda abaixo do mapa;
- mesma escala de cor quando painéis são comparáveis.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

H = Path(__file__).resolve().parent
D, R = H / "dados", H / "resultados"
F = H.parent / "artigo" / "figuras_v2"
F.mkdir(exist_ok=True)

mpl.rcParams.update({
    "font.family": "Noto Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
    "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444", "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "figure.dpi": 100,
})
TINTA, FUNDO = "#222222", "#f1f1ef"
C_EUC, C_PE, C_CAR = "#8c8c8c", "#1b6f8a", "#c4622d"
SEQ6 = ["#fff1cf", "#fdd49e", "#fca86b", "#e9713e", "#c4421f", "#7f1d0e"]

s = gpd.read_file(D / "setores_resultados.gpkg")
u = gpd.read_file(D / "ubs.gpkg")
RES = json.load(open(R / "resultados.json"))
povo = s["pop"] > 0
contorno = s.dissolve()
mun_rm = gpd.read_file(H.parent / "RM_Campinas" / "Shapes_RM Campinas" / "Municбpios_RM_Campinas.shp").to_crs(31983)

# ---------------------------------------------------- mancha habitada (dasimetria)
fp_file = D / "mancha_habitada.gpkg"
if not fp_file.exists():
    cn = pd.read_csv(H.parent / "dados" / "raw" / "ibge2022" / "3509502_CAMPINAS.csv", sep=";", dtype=str,
                     usecols=["COD_ESPECIE", "LATITUDE", "LONGITUDE", "NV_GEO_COORD"])
    cn = cn[cn.COD_ESPECIE.isin(["1", "2"]) & cn.NV_GEO_COORD.isin(["1", "2", "3"])]
    p = gpd.GeoSeries(gpd.points_from_xy(cn.LONGITUDE.astype(float), cn.LATITUDE.astype(float)), crs=4674).to_crs(31983)
    cel = np.unique(np.c_[np.floor(p.x / 100), np.floor(p.y / 100)].astype(int), axis=0)
    boxes = shapely.box(cel[:, 0] * 100, cel[:, 1] * 100, cel[:, 0] * 100 + 100, cel[:, 1] * 100 + 100)
    fp = shapely.union_all(boxes).buffer(30).buffer(-30)
    gpd.GeoDataFrame(geometry=[fp], crs=31983).to_file(fp_file)
fp = gpd.read_file(fp_file)
sh = gpd.overlay(s[povo], fp, how="intersection", keep_geom_type=True)  # setores recortados


def base(ax):
    contorno.plot(ax=ax, color=FUNDO, lw=0)
    contorno.boundary.plot(ax=ax, color="#777777", lw=0.45)
    ax.set_axis_off(); ax.set_aspect("equal")


def escala(ax, km=5):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    x = x0 + 0.03 * (x1 - x0); y = y0 + 0.03 * (y1 - y0)
    ax.plot([x, x + km * 1000], [y, y], color=TINTA, lw=1.3, solid_capstyle="butt")
    ax.text(x + km * 500, y + 0.015 * (y1 - y0), f"{km} km", ha="center", va="bottom", fontsize=6.5, color=TINTA)
    xn, yn = x1 - 0.05 * (x1 - x0), y1 - 0.13 * (y1 - y0)
    ax.annotate("", xy=(xn, yn + 0.07 * (y1 - y0)), xytext=(xn, yn), arrowprops=dict(arrowstyle="-|>", color=TINTA, lw=0.8))
    ax.text(xn, yn - 0.01 * (y1 - y0), "N", ha="center", va="top", fontsize=7, fontweight="bold", color=TINTA)


def legenda_baixo(ax, handles, titulo, ncol=3):
    ax.legend(handles=handles, title=titulo, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=ncol,
              fontsize=6.8, title_fontsize=7.2, handlelength=1.3, handleheight=0.9, columnspacing=1.1,
              borderaxespad=0.2)


def classes(ax, col, bins, cores, rotulos, titulo, ncol=3, dados=None):
    dados = sh if dados is None else dados
    dados.plot(ax=ax, column=col, cmap=ListedColormap(cores), norm=BoundaryNorm(bins, len(cores)), lw=0)
    hs = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(cores, rotulos)]
    legenda_baixo(ax, hs, titulo, ncol)


def pontos_ubs(ax, s_=5):
    ax.scatter(u.geometry.x, u.geometry.y, s=s_, color=TINTA, lw=0, zorder=5)


def rotulo(ax, t, x=0.0, y=1.0):
    ax.text(x, y, t, transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="top", color=TINTA)


def salvar(fig, nome):
    fig.savefig(F / f"{nome}.png"); fig.savefig(F / f"{nome}.pdf")
    plt.close(fig); print("figura:", nome)


def br(v, d=1):
    return f"{v:.{d}f}".replace(".", ",")


# ------------------------------------------------- Fig. 1 área de estudo
fig = plt.figure(figsize=(7.0, 4.3))
ax = fig.add_axes([0.0, 0.08, 0.70, 0.92])
base(ax)
bins = [0, 2000, 5000, 10000, 20000, 1e9]
cores = ["#e7e5f2", "#c3c0dd", "#9d97c6", "#7469ad", "#4a2f86"]
sh.plot(ax=ax, column="dens_hab_km2", cmap=ListedColormap(cores), norm=BoundaryNorm(bins, 5), lw=0)
ax.scatter(u.geometry.x, u.geometry.y, s=4 + 6 * u.equipes, facecolor="#f2b600", edgecolor=TINTA, lw=0.45, zorder=5)
escala(ax)
h1 = [Patch(facecolor=c, label=l) for c, l in zip(cores, ["< 2 mil", "2–5 mil", "5–10 mil", "10–20 mil", "> 20 mil"])]
h1.append(Patch(facecolor=FUNDO, edgecolor="#bbbbbb", lw=0.4, label="Área sem endereços\nresidenciais"))
l1 = ax.legend(handles=h1, title="Densidade do setor (hab./km², 2022)", loc="upper left", bbox_to_anchor=(1.0, 0.50),
               fontsize=6.8, title_fontsize=7.2, handlelength=1.3, alignment="left")
ax.add_artist(l1)
h2 = [Line2D([], [], ls="", marker="o", ms=np.sqrt(4 + 6 * k), mfc="#f2b600", mec=TINTA, mew=0.45, label=f"{k} equipes")
      for k in (2, 4, 6)]
ax.legend(handles=h2, title="UBS (equipes eSF + eAP)", loc="upper left", bbox_to_anchor=(1.0, 0.14), ncol=3,
          fontsize=6.8, title_fontsize=7.2, handletextpad=0.2, columnspacing=0.8, alignment="left")
ax2 = fig.add_axes([0.71, 0.58, 0.28, 0.40])
mun_rm.plot(ax=ax2, color="#ececec", edgecolor="#a0a0a0", lw=0.35)
contorno.plot(ax=ax2, color="#4a2f86")
ax2.set_axis_off(); ax2.set_aspect("equal")
ax2.set_title("Região Metropolitana de Campinas", fontsize=7, color="#444", pad=2)
salvar(fig, "fig1_area_estudo")

# -------------------------------------- Fig. 2 euclidiana × rede
fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.9), gridspec_kw={"wspace": 0.42})
sp = s[povo]
a.scatter(sp.d_euclid, sp.d_pe, s=sp["pop"] / 120, alpha=0.3, color=C_PE, lw=0)
xm, ym = 4.0, 6.0
for k, ls in [(1, "-"), (1.45, "--"), (2, ":")]:
    a.plot([0, xm], [0, k * xm], color="#666", lw=0.7, ls=ls, zorder=0)
    xt = min(xm, ym / k) * 0.97
    a.text(xt, k * xt, f" {br(k, 2) if k == 1.45 else int(k)}×", fontsize=6.8, color="#555", ha="left" if k < 2 else "right", va="bottom")
a.set_xlim(0, xm); a.set_ylim(0, ym)
a.set_xlabel("Linha reta até a UBS mais próxima (km)")
a.set_ylabel("Caminho pela rede a pé (km)")
rotulo(a, "a", -0.2, 1.04)
P = s["pop"].sum()
xs = np.linspace(0, 4, 401)
for col, cor, nome in [("d_euclid", C_EUC, "Linha reta"), ("d_pe", C_PE, "Rede a pé"), ("d_carro", C_CAR, "Rede viária (carro)")]:
    b.plot(xs, [100 * s["pop"][s[col] <= x].sum() / P for x in xs], color=cor, lw=1.6, label=nome)
for x in (1, 2):
    b.axvline(x, color="#cfcfcf", lw=0.6, zorder=0)

y_e = 100 * s["pop"][s.d_euclid <= 2].sum() / P; y_p = 100 * s["pop"][s.d_pe <= 2].sum() / P
b.annotate("", xy=(2, y_p), xytext=(2, y_e), arrowprops=dict(arrowstyle="<->", color=TINTA, lw=0.6, shrinkA=0, shrinkB=0))
b.annotate(f"além de 2 km:\n{br(100-y_e)}% em linha reta\n{br(100-y_p)}% pela rede a pé", xy=(2, (y_e + y_p) / 2),
           xytext=(2.35, 55), fontsize=6.5, color=TINTA, va="center",
           arrowprops=dict(arrowstyle="-", color="#888", lw=0.5))
b.set_xlabel("Distância à UBS mais próxima (km)")
b.set_ylabel("População com UBS dentro da distância (%)")
b.set_ylim(0, 100); b.set_xlim(0, 4)
b.legend(loc="lower right", fontsize=7)
rotulo(b, "b", -0.27, 1.04)
salvar(fig, "fig2_euclid_vs_rede")

# ------------------------------------------- Fig. 3 mapas de distância
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.9), gridspec_kw={"wspace": 0.04})
base(axs[0])
classes(axs[0], "d_pe", [0, 0.5, 1, 1.5, 2, 3, 99], SEQ6, ["até 0,5", "0,5–1", "1–1,5", "1,5–2", "2–3", "mais de 3"],
        "Distância a pé à UBS mais próxima (km)")
pontos_ubs(axs[0]); rotulo(axs[0], "a"); escala(axs[0])
base(axs[1])
sh["recl"] = np.select([(sh.d_euclid > 2), (sh.d_pe > 2), (sh.d_pe > 1)], [3, 2, 1], 0)
classes(axs[1], "recl", [-0.5, 0.5, 1.5, 2.5, 3.5], ["#d9d9d9", "#9ecae1", "#f08a4b", "#9e1b1b"],
        ["até 1 km a pé", "1–2 km a pé", "além de 2 km só pela rede", "além de 2 km também em linha reta"],
        "Classificação do setor", ncol=2)
pontos_ubs(axs[1]); rotulo(axs[1], "b")
salvar(fig, "fig3_mapas_distancia")

# --------------------------------------- Fig. 4 E2SFCA e LISA
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.9), gridspec_kw={"wspace": 0.04})
ref = 1e4 / 3000
bins = [-1e-9, 1e-9, 0.5 * ref, 0.75 * ref, ref, 1.25 * ref, 1e9]
cores = ["#a8a8a8", "#b2182b", "#ef8a62", "#fddbc7", "#92c5de", "#2166ac"]
base(axs[0])
classes(axs[0], "A_pe", bins, cores,
        ["0 (sem UBS a 2 km)", f"< {br(.5*ref)}", f"{br(.5*ref)}–{br(.75*ref)}", f"{br(.75*ref)}–{br(ref)}",
         f"{br(ref)}–{br(1.25*ref)}", f"> {br(1.25*ref)}"], "E2SFCA (equipes por 10 mil hab.;\nparâmetro da Portaria 3.493/2024: 3,3)", ncol=2)
pontos_ubs(axs[0], 3); rotulo(axs[0], "a"); escala(axs[0])
base(axs[1])
ordem = ["Alto-Alto", "Baixo-Baixo", "Alto-Baixo", "Baixo-Alto", "Não significativo"]
cor_l = {"Alto-Alto": "#2166ac", "Baixo-Baixo": "#b2182b", "Alto-Baixo": "#92c5de", "Baixo-Alto": "#f4a582",
         "Não significativo": "#d9d9d9"}
sh["lisa_i"] = sh.lisa.map({k: i for i, k in enumerate(ordem)})
classes(axs[1], "lisa_i", np.arange(-0.5, 5), [cor_l[k] for k in ordem],
        [f"{k} ({(s.lisa == k).sum()})" for k in ordem], "LISA do E2SFCA\n(FDR 5%; nº de setores)", ncol=2)
rotulo(axs[1], "b")
salvar(fig, "fig4_e2sfca_lisa")

# ------------------------------------------- Fig. 5 gradiente por renda
df = s[povo & s.renda_resp_media.notna()].copy()
o = np.argsort(df.renda_resp_media.to_numpy())
cw = np.cumsum(df["pop"].to_numpy()[o]) / df["pop"].sum()
dec = np.empty(len(df), int); dec[o] = np.clip(np.ceil(cw * 10 - 1e-9), 1, 10)
df["decil"] = dec
rng = np.random.default_rng(1)


# IC por bootstrap espacial em blocos: bloco = área da UBS mais próxima pela rede a pé
df["bloco"] = (np.load(D / "dist_pe.npy").argmin(1))[df.index.to_numpy()]


def media_ic(g, v):
    w = g["pop"].to_numpy()
    est = np.average(v, weights=w)
    blk = g["bloco"].to_numpy(); ub = np.unique(blk)
    pos = {b: np.where(blk == b)[0] for b in ub}
    bs = [np.average(v[ii], weights=w[ii]) for ii in
          (np.concatenate([pos[b] for b in rng.choice(ub, len(ub))]) for _ in range(400))]
    return est, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def serie(ax, fun, cor, nome=None):
    e = np.array([media_ic(g, fun(g)) for _, g in df.groupby("decil")])
    ax.fill_between(x, e[:, 1], e[:, 2], color=cor, alpha=0.18, lw=0)
    ax.plot(x, e[:, 0], color=cor, marker="o", ms=2.8, lw=1.3, label=nome)


fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.6), gridspec_kw={"wspace": 0.45})
x = np.arange(1, 11)
serie(axs[0], lambda g: g.d_euclid.to_numpy(), C_EUC, "Linha reta")
serie(axs[0], lambda g: g.d_pe.to_numpy(), C_PE, "Rede a pé")
axs[0].set_ylabel("Distância média à UBS (km)"); axs[0].legend(fontsize=6.8, loc="upper left")
serie(axs[1], lambda g: 100 * (g.d_pe > 1).to_numpy(float), "#e9713e", "além de 1 km")
serie(axs[1], lambda g: 100 * (g.d_pe > 2).to_numpy(float), "#7f1d0e", "além de 2 km")
axs[1].set_ylabel("População a pé além do limiar (%)"); axs[1].legend(fontsize=6.8, loc="upper left")
serie(axs[2], lambda g: g.A_pe.to_numpy(), C_PE)
axs[2].axhline(ref, color="#999", lw=0.7, ls="--")
axs[2].text(1.1, ref * 1.03, "parâmetro: 1 eSF por 3 mil hab.", fontsize=6.3, color="#666", va="bottom")
axs[2].set_ylabel("E2SFCA (equipes por 10 mil hab.)")
for k, a in enumerate(axs):
    a.set_xticks(x); a.set_xlabel("Decil de renda (1 = mais pobre)"); a.set_ylim(bottom=0)
    rotulo(a, "abc"[k], -0.3, 1.06)
axs[2].set_ylim(0, ref * 1.25)
salvar(fig, "fig5_gradiente_renda")

# ------------------------------------------- Fig. 6 sensibilidade
sens = pd.read_csv(R / "tab_sensibilidade.csv")
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw={"wspace": 0.35, "width_ratios": [1, 1.15]})
for met, cor, nome in [("pe", C_PE, "Rede a pé"), ("euclid", C_EUC, "Linha reta")]:
    g = sens[(sens.metrica == met) & (sens.beta == 1.0)]
    axs[0].plot(g.d0, g.pct_zero, color=cor, marker="o", ms=3, lw=1.3, label=nome)
axs[0].set_xlabel("Raio de captação $d_0$ (km)"); axs[0].set_ylabel("População sem UBS no raio (%)")
axs[0].legend(fontsize=7); axs[0].set_ylim(bottom=0)
piv = sens[sens.metrica == "pe"].pivot(index="beta", columns="d0", values="rho_spearman_vs_base")
im = axs[1].imshow(piv.to_numpy(), cmap="Blues", vmin=0.4, vmax=1, aspect="auto", origin="lower")
axs[1].set_xticks(range(piv.shape[1]), [f"{v:g}".replace(".", ",") for v in piv.columns])
axs[1].set_yticks(range(piv.shape[0]), [f"{v:g}".replace(".", ",") for v in piv.index])
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        v = piv.to_numpy()[i, j]
        axs[1].text(j, i, br(v, 2), ha="center", va="center", fontsize=6.3, color="white" if v > 0.82 else TINTA)
axs[1].set_xlabel("Raio de captação $d_0$ (km)"); axs[1].set_ylabel("Decaimento β")
axs[1].spines[:].set_visible(False); axs[1].tick_params(length=0)
cb = fig.colorbar(im, ax=axs[1], fraction=0.05, pad=0.03); cb.outline.set_visible(False)
cb.set_label("ρ de Spearman com o cenário base", fontsize=7)
rotulo(axs[0], "a", -0.2, 1.06); rotulo(axs[1], "b", -0.2, 1.06)
salvar(fig, "fig6_sensibilidade")

# ------------------------------------------- Fig. 7 alocação
aloc = pd.read_csv(R / "tab_alocacao.csv")
nov = pd.read_csv(R / "tab_novas_ubs.csv")
neq = pd.read_csv(R / "tab_novas_ubs_equidade.csv")
fig = plt.figure(figsize=(7.0, 3.7))
ax = fig.add_axes([0.0, 0.12, 0.56, 0.88])
base(ax)
sh["sit"] = np.select([(sh.d_pe > 2) & (sh.d_pe_pos <= 2), (sh.d_pe_pos > 2)], [2, 1], 0)
sh.plot(ax=ax, column="sit", cmap=ListedColormap(["#dcdcdc", "#f4a582", "#1b9e77"]), norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5], 3), lw=0)
pontos_ubs(ax, 4)
ax.scatter(nov.x_orig, nov.y_orig, s=80, marker="*", color="#1b9e77", edgecolor=TINTA, lw=0.5, zorder=6)
ax.scatter(neq.x_orig, neq.y_orig, s=26, marker="D", color="#7b3294", edgecolor="white", lw=0.6, zorder=6)
hs = [Patch(facecolor="#dcdcdc", label="UBS a até 2 km a pé"), Patch(facecolor="#f4a582", label="além de 2 km mesmo após"),
      Patch(facecolor="#1b9e77", label="passa a até 2 km"),
      Line2D([], [], ls="", marker="o", ms=2.5, color=TINTA, label="UBS existente"),
      Line2D([], [], ls="", marker="*", ms=8, color="#1b9e77", mec=TINTA, mew=0.5, label="nova: máxima cobertura"),
      Line2D([], [], ls="", marker="D", ms=4.5, color="#7b3294", mec="white", label="nova: foco nos 40% mais pobres")]
legenda_baixo(ax, hs, "Simulação com 5 novas UBS (máxima cobertura)", ncol=2)
rotulo(ax, "a"); escala(ax)
b = fig.add_axes([0.66, 0.30, 0.33, 0.62])
b.plot(aloc.p, aloc.pop_coberta_nova / 1000, color="#1b9e77", marker="o", ms=3, lw=1.4, label="Máxima cobertura (MCLP)")
b.plot(aloc.p, aloc.pop_coberta_heuristica_v1 / 1000, color="#999", marker="s", ms=2.8, lw=1.2, label="Regra gulosa (setor mais populoso)")
b.set_xlabel("Número de novas UBS"); b.set_ylabel("Pessoas que passam a até 2 km (mil)")
b.set_xticks(aloc.p); b.legend(fontsize=6.8, loc="upper left"); b.set_ylim(bottom=0)
rotulo(b, "b", -0.3, 1.08)
salvar(fig, "fig7_alocacao")

# ------------------------------------------- Fig. A1 decaimento
fig, ax = plt.subplots(figsize=(3.4, 2.2))
d = np.linspace(0, 2.5, 300)
for beta, ls in [(0.5, ":"), (1, "-"), (2, "--")]:
    w = np.exp(-beta * (d / 2) ** 2); w[d > 2] = 0
    ax.plot(d, w, color=C_PE, ls=ls, lw=1.3, label=f"β = {br(beta, 1)}")
ax.set_xlabel("Distância pela rede (km)"); ax.set_ylabel("Peso $w(d)$"); ax.legend(fontsize=7)
ax.set_ylim(0, 1.05)
salvar(fig, "figA1_decaimento")
