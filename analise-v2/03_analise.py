"""Etapa 3 — acessibilidade, equidade, autocorrelação, regressão e alocação.

Todas as estatísticas populacionais são ponderadas pela população do Censo 2022.
Resultados em analise-v2/resultados/ (CSV/JSON) — o artigo cita só estes números.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy import stats
from scipy.optimize import milp, LinearConstraint, Bounds
import libpysal
from esda.moran import Moran, Moran_Local
import spreg

H = Path(__file__).resolve().parent
D, R = H / "dados", H / "resultados"
R.mkdir(exist_ok=True)
rng = np.random.default_rng(20260306)
RES = {}

set_ = gpd.read_file(D / "setores.gpkg")
ubs = gpd.read_file(D / "ubs.gpkg")
M = {k: np.load(D / f"dist_{k}.npy") / 1000 for k in ["euclid", "pe", "carro"]}  # km
pop = set_["pop"].to_numpy(float)
S = ubs["equipes"].to_numpy(float)
P = pop.sum()
povo = pop > 0


def wmean(x, w=pop):
    m = ~np.isnan(x) & (w > 0)
    return float(np.average(x[m], weights=w[m]))


def wquant(x, q, w=pop):
    m = ~np.isnan(x) & (w > 0)
    o = np.argsort(x[m]); cw = np.cumsum(w[m][o]) / w[m].sum()
    return float(np.interp(q, cw, x[m][o]))


# ------------------------------------------------------------ 1. distâncias
for k in M:
    set_[f"d_{k}"] = M[k].min(1)
set_["razao_pe_euclid"] = set_.d_pe / set_.d_euclid.clip(lower=0.05)
set_["razao_carro_euclid"] = set_.d_carro / set_.d_euclid.clip(lower=0.05)
# razão de desvio no par setor–UBS mais próxima pela rede (circuitry ratio)
j = M["pe"].argmin(1)
set_["circuity_pe"] = M["pe"][np.arange(len(j)), j] / M["euclid"][np.arange(len(j)), j].clip(0.05)

tab_dist = []
for k, nome in [("euclid", "Euclidiana"), ("pe", "Rede a pé"), ("carro", "Rede viária (carro)")]:
    d = set_[f"d_{k}"].to_numpy()
    linha = {"metrica": nome, "media_pond_km": wmean(d), "mediana_pond_km": wquant(d, .5),
             "p90_pond_km": wquant(d, .9), "max_km": float(d[povo].max())}
    for lim in [1.0, 1.5, 2.0]:
        linha[f"pop_gt_{lim}"] = float(pop[d > lim].sum())
        linha[f"pct_gt_{lim}"] = float(100 * pop[d > lim].sum() / P)
        linha[f"setores_gt_{lim}"] = int(((d > lim) & povo).sum())
    tab_dist.append(linha)
tab_dist = pd.DataFrame(tab_dist)
tab_dist.to_csv(R / "tab_distancias.csv", index=False)
print(tab_dist.round(3).T)

ok = povo & (set_.d_euclid > 0.2)
RES["razao_pe"] = {"media_pond": wmean(set_.razao_pe_euclid.where(ok).to_numpy()),
                   "mediana_pond": wquant(set_.razao_pe_euclid.where(ok).to_numpy(), .5),
                   "p10": wquant(set_.razao_pe_euclid.where(ok).to_numpy(), .1),
                   "p90": wquant(set_.razao_pe_euclid.where(ok).to_numpy(), .9)}
RES["razao_carro"] = {"media_pond": wmean(set_.razao_carro_euclid.where(ok).to_numpy()),
                      "mediana_pond": wquant(set_.razao_carro_euclid.where(ok).to_numpy(), .5)}
RES["circuity_pe_mediana"] = wquant(set_.circuity_pe.where(ok).to_numpy(), .5)
# reclassificação: euclid <= 2 mas rede a pé > 2
for lim in [1.0, 2.0]:
    rc = (set_.d_euclid <= lim) & (set_.d_pe > lim)
    RES[f"reclass_{lim}"] = {"pop": float(pop[rc].sum()), "pct": float(100 * pop[rc].sum() / P),
                             "setores": int((rc & povo).sum())}
print(json.dumps({k: RES[k] for k in RES}, indent=1))

# ---------------------------------------------------------- 2. E2SFCA
def e2sfca(Dm, d0, beta, supply=S):
    W = np.exp(-beta * (Dm / d0) ** 2)
    W[Dm > d0] = 0.0
    dem = (pop[:, None] * W).sum(0)
    Rj = np.divide(supply, dem, out=np.zeros_like(supply), where=dem > 0)
    return (W * Rj[None, :]).sum(1) * 1e4  # equipes por 10 mil hab.


def gini_pond(x, w=pop):
    m = (w > 0) & ~np.isnan(x)
    x, w = x[m], w[m]
    o = np.argsort(x); x, w = x[o], w[o]
    cw = np.cumsum(w) / w.sum(); cx = np.cumsum(x * w) / (x * w).sum()
    return float(1 - np.sum((cx[1:] + cx[:-1]) * np.diff(cw)) - cx[0] * cw[0])


D0, BETA = 2.0, 1.0
for k in ["pe", "euclid", "carro"]:
    set_[f"A_{k}"] = e2sfca(M[k], D0, BETA)
A = set_.A_pe.to_numpy()
RES["e2sfca"] = {"d0_km": D0, "beta": BETA, "media_pond": wmean(A), "oferta_por_10mil_municipal": 1e4 * S.sum() / P,
                 "gini_pond": gini_pond(A), "pct_pop_A_zero": float(100 * pop[A == 0].sum() / P),
                 "pct_pop_abaixo_1_por_3000": float(100 * pop[A < 1e4 / 3000].sum() / P),
                 "pct_pop_abaixo_1_por_3500": float(100 * pop[A < 1e4 / 3500].sum() / P),
                 "pct_pop_abaixo_metade_ref": float(100 * pop[(A > 0) & (A < 0.5e4 / 3000)].sum() / P),
                 "pop_potencial_coberta_3000": float(S.sum() * 3000), "pct_cobertura_potencial_3000": float(100 * S.sum() * 3000 / P),
                 "pct_pop_abaixo_1_por_3500_sem_zero": float(100 * pop[(A < 1e4 / 3500) & (A > 0)].sum() / P),
                 "gini_pond_euclid": gini_pond(set_.A_euclid.to_numpy())}
print("E2SFCA:", RES["e2sfca"])

sens = []
for d0 in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]:
    for beta in [0.5, 1.0, 1.5, 2.0]:
        for k in ["pe", "euclid"]:
            a = e2sfca(M[k], d0, beta)
            sens.append({"metrica": k, "d0": d0, "beta": beta, "gini": gini_pond(a),
                         "pct_zero": 100 * pop[a == 0].sum() / P,
                         "pct_abaixo_ref": 100 * pop[a < 1e4 / 3000].sum() / P,
                         "rho_spearman_vs_base": stats.spearmanr(a[povo], A[povo]).statistic})
sens = pd.DataFrame(sens)
sens.to_csv(R / "tab_sensibilidade.csv", index=False)
print(sens[(sens.beta == 1) ].round(3))

# --------------------------------------------- 3. desigualdade por renda (2022)
df = set_[povo & set_.renda_resp_media.notna()].copy()
w = df["pop"].to_numpy()
o = np.argsort(df.renda_resp_media.to_numpy())
cw = np.cumsum(w[o]) / w.sum()
q = np.empty(len(df), int); q[o] = np.clip(np.ceil(cw * 5 - 1e-9), 1, 5)
df["quintil"] = q.astype(int)
quint = []
for qq, g in df.groupby("quintil"):
    gw = g["pop"].to_numpy()
    quint.append({"quintil": qq, "renda_media": np.average(g.renda_resp_media, weights=gw),
                  "pop": gw.sum(), "setores": len(g),
                  "d_euclid": np.average(g.d_euclid, weights=gw), "d_pe": np.average(g.d_pe, weights=gw),
                  "pct_pe_gt1": 100 * gw[g.d_pe > 1].sum() / gw.sum(),
                  "pct_pe_gt2": 100 * gw[g.d_pe > 2].sum() / gw.sum(),
                  "pct_euclid_gt2": 100 * gw[g.d_euclid > 2].sum() / gw.sum(),
                  "A_pe": np.average(g.A_pe, weights=gw),
                  "razao_pe": np.average(g.razao_pe_euclid.where(g.d_euclid > .2).fillna(g.razao_pe_euclid.median()), weights=gw)})
quint = pd.DataFrame(quint)
quint.to_csv(R / "tab_quintis.csv", index=False)
print(quint.round(3))


def conc_index(y, rank_var, w):
    """Índice de concentração (Wagstaff/Kakwani) ponderado; <0: y concentrado nos mais pobres."""
    o = np.argsort(rank_var); y, w = y[o], w[o]
    r = (np.cumsum(w) - w / 2) / w.sum()
    mu = np.average(y, weights=w)
    return float(2 * np.average((y - mu) * (r - np.average(r, weights=w)), weights=w) / mu)


def boot_ci(fun, n=999):
    idx = np.arange(len(df)); vals = []
    for _ in range(n):
        b = rng.choice(idx, len(idx), replace=True)
        vals.append(fun(df.iloc[b]))
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


ci_fun = lambda g, col: conc_index(g[col].to_numpy(), g.renda_resp_media.to_numpy(), g["pop"].to_numpy())
RES["concentracao"] = {}
for col in ["A_pe", "d_pe", "d_euclid"]:
    RES["concentracao"][col] = {"CI": ci_fun(df, col), "IC95": boot_ci(lambda g: ci_fun(g, col), 499)}
RES["spearman_renda_dpe"] = stats.spearmanr(df.renda_resp_media, df.d_pe).statistic
RES["spearman_renda_A"] = stats.spearmanr(df.renda_resp_media, df.A_pe).statistic
RES["spearman_renda_razao"] = stats.spearmanr(df.renda_resp_media[df.d_euclid > .2], df.razao_pe_euclid[df.d_euclid > .2]).statistic
print("concentração:", RES["concentracao"])

# --------------------------------------- 4. autocorrelação (setores povoados)
sp = set_[povo].reset_index(drop=True)
np.random.seed(1)
# a malha 2022 tem microfolgas entre polígonos: contiguidade com tolerância de 2 m
wq = libpysal.weights.fuzzy_contiguity(sp, buffering=True, buffer=2.0, silence_warnings=True)
n_ilhas = len(wq.islands)
if n_ilhas:
    wq = libpysal.weights.attach_islands(wq, libpysal.weights.KNN.from_array(np.c_[sp.x_orig, sp.y_orig], k=1))
wq.transform = "r"
RES["W"] = {"componentes": int(wq.n_components), "n": wq.n, "media_vizinhos": float(np.mean(list(wq.cardinalities.values()))), "ilhas": n_ilhas}
mor = {}
for col, nome in [("A_pe", "Acessibilidade E2SFCA (rede a pé)"), ("d_pe", "Distância à UBS (rede a pé)"),
                  ("razao_pe_euclid", "Razão rede/euclidiana"), ("renda_resp_media", "Renda média do responsável (2022)"),
                  ("ivs_2010", "IVS (2010)")]:
    x = sp[col].fillna(sp[col].median()).to_numpy()
    m = Moran(x, wq, permutations=999)
    mor[nome] = {"I": m.I, "p_sim": m.p_sim, "z": m.z_sim}
pd.DataFrame(mor).T.to_csv(R / "tab_moran.csv")
print(pd.DataFrame(mor).T.round(3))

lm = Moran_Local(sp.A_pe.to_numpy(), wq, permutations=9999, seed=1)
p = lm.p_sim
# Benjamini-Hochberg
o = np.argsort(p); n = len(p)
thr = np.where(p[o] <= 0.05 * (np.arange(1, n + 1) / n))[0]
pcrit = p[o][thr.max()] if len(thr) else 0
sig = p <= pcrit
lab = np.array(["Não significativo"] * n, dtype=object)
quad = {1: "Alto-Alto", 2: "Baixo-Alto", 3: "Baixo-Baixo", 4: "Alto-Baixo"}
for k, v in quad.items():
    lab[sig & (lm.q == k)] = v
sp["lisa"] = lab
set_["lisa"] = set_.cd_setor.map(dict(zip(sp.cd_setor, sp.lisa))).fillna("Sem população")
RES["lisa"] = {"p_crit_fdr": float(pcrit), **{k: {"setores": int((lab == k).sum()), "pop": float(sp["pop"][lab == k].sum())}
               for k in quad.values()}}
print("LISA:", RES["lisa"])

# ------------------------------------------------------- 5. regressão
reg = sp[sp.renda_resp_media.notna()].reset_index(drop=True)
wr = libpysal.weights.fuzzy_contiguity(reg, buffering=True, buffer=2.0, silence_warnings=True)
if wr.islands:
    wr = libpysal.weights.attach_islands(wr, libpysal.weights.KNN.from_array(np.c_[reg.x_orig, reg.y_orig], k=1))
wr.transform = "r"
from pyproj import Transformer
cx, cy = Transformer.from_crs(4326, 31983, always_xy=True).transform(-47.0608, -22.9056)  # Largo do Rosário
reg["log_renda"] = np.log(reg.renda_resp_media)
reg["log_dens"] = np.log1p(reg.dens_hab_km2)
reg["dist_centro"] = np.hypot(reg.x_orig - cx, reg.y_orig - cy) / 1000
reg["rural"] = (reg.SITUACAO == "Rural").astype(float)
reg["log_dpe"] = np.log(reg.d_pe)
xs = ["log_renda", "log_dens", "dist_centro", "rural"]
X = reg[xs].to_numpy(); y = reg[["log_dpe"]].to_numpy()
ols = spreg.OLS(y, X, w=wr, spat_diag=True, moran=True, robust="white", name_y="log_dist_pe", name_x=xs)
sem = spreg.ML_Error(y, X, w=wr, name_y="log_dist_pe", name_x=xs)
lag = spreg.ML_Lag(y, X, w=wr, name_y="log_dist_pe", name_x=xs)
sdm = spreg.ML_Lag(y, X, w=wr, slx_lags=1, name_y="log_dist_pe", name_x=xs)
res_sem = Moran(sem.e_filtered.flatten(), wr, permutations=999)
res_lag = Moran(lag.u.flatten(), wr, permutations=999)


def coefs(m, extra=()):
    se = np.sqrt(np.diag(m.vm)).flatten()
    names = m.name_x + list(extra)
    b = m.betas.flatten()
    zz = b / se
    return pd.DataFrame({"var": names[:len(b)], "coef": b, "ep": se[:len(b)], "p": 2 * stats.norm.sf(np.abs(zz))})


tabs = {"OLS (EP robustos)": coefs(ols), "SEM": coefs(sem), "SAR": coefs(lag), "SDM": coefs(sdm)}
for k, t in tabs.items():
    t.insert(0, "modelo", k)
coef = pd.concat(tabs.values())
coef.to_csv(R / "tab_regressao.csv", index=False)
lr_sdm_sem = 2 * (sdm.logll - sem.logll)
RES["regressao"] = {
    "n": int(len(reg)), "y": "log(distância a pé à UBS mais próxima)",
    "ols_r2": float(ols.r2), "ols_moran_res": float(ols.moran_res[0]), "ols_aic": float(ols.aic),
    "lm": {"LM_err": ols.lm_error, "LM_lag": ols.lm_lag, "RLM_err": ols.rlm_error, "RLM_lag": ols.rlm_lag},
    "sem": {"lambda": float(sem.lam), "aic": float(sem.aic), "logll": float(sem.logll), "moran_res": res_sem.I},
    "sar": {"rho": float(lag.rho), "aic": float(lag.aic), "logll": float(lag.logll), "moran_res": res_lag.I},
    "sdm": {"rho": float(sdm.rho), "aic": float(sdm.aic), "logll": float(sdm.logll)},
    "LR_sdm_vs_sem": {"stat": float(lr_sdm_sem), "gl": len(xs), "p": float(stats.chi2.sf(lr_sdm_sem, len(xs)))},
}
RES["regressao"]["lm"] = {k: [float(v[0]), float(v[1])] for k, v in RES["regressao"]["lm"].items()}
print(coef.round(4).to_string()); print(json.dumps(RES["regressao"], indent=1))

# ------------------------------------------------------- 6. alocação (MCLP)
# candidatos: origens de setores povoados a > 1 km a pé de qualquer UBS
import osmnx as ox, networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
G = ox.load_graphml(D / "rede_pe.graphml")
G = ox.project_graph(G, to_crs="EPSG:31983").to_undirected()
G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
nodes = list(G.nodes); ix = {n: i for i, n in enumerate(nodes)}
xy = np.array([[G.nodes[n]["x"], G.nodes[n]["y"]] for n in nodes])
r_, c_, w_ = zip(*[(ix[u], ix[v], d["length"]) for u, v, d in G.edges(data=True)])
Ag = csr_matrix((w_, (r_, c_)), shape=(len(nodes),) * 2); Ag = Ag.maximum(Ag.T)
tree = cKDTree(xy)
d_o, n_o = tree.query(np.c_[set_.x_orig, set_.y_orig])
cand = np.where(povo & (set_.d_pe > 1.0))[0]
Dc = dijkstra(Ag, directed=False, indices=n_o[cand])[:, n_o] + d_o[cand][:, None] + d_o[None, :]
Dc = Dc.T / 1000  # (setores, candidatos) km
np.save(D / "dist_candidatos.npy", Dc)
LIM = 2.0
coberto0 = set_.d_pe.to_numpy() <= LIM
dem = np.where(~coberto0, pop, 0)  # só a população ainda não coberta
dem_idx = np.where(dem > 0)[0]
a = (Dc[dem_idx] <= LIM).astype(float)  # (dem, cand)
aloc = []
for p_ in range(1, 11):
    nc, nd = len(cand), len(dem_idx)
    # variáveis: x_j (cand), y_i (demanda) ; max sum pop_i y_i
    cobj = np.r_[np.zeros(nc), -dem[dem_idx]]
    A1 = np.c_[-a, np.eye(nd)]                      # y_i - sum_j a_ij x_j <= 0
    A2 = np.r_[np.ones(nc), np.zeros(nd)][None, :]  # sum x_j = p
    cons = [LinearConstraint(A1, -np.inf, 0), LinearConstraint(A2, p_, p_)]
    sol = milp(cobj, constraints=cons, integrality=np.r_[np.ones(nc), np.zeros(nd)],
               bounds=Bounds(0, 1), options={"time_limit": 120})
    xsel = cand[np.where(sol.x[:nc] > 0.5)[0]]
    ganho = -sol.fun
    aloc.append({"p": p_, "pop_coberta_nova": ganho, "pct_desertos_resolvidos": 100 * ganho / dem.sum(),
                 "pct_pop_desertos_restante": 100 * (dem.sum() - ganho) / P, "setores_escolhidos": list(set_.cd_setor.iloc[xsel])})
    if p_ == 5:
        sel5 = xsel
aloc = pd.DataFrame(aloc)
# heurística da v1: setor deserto mais populoso, iterativo
cov = coberto0.copy(); ganho_v1 = []; chosen = []
for _ in range(10):
    cands_v1 = [c for c in cand if not cov[c]]
    best = max(cands_v1, key=lambda c: pop[c])
    k = np.where(cand == best)[0][0]
    novo = (~cov) & (Dc[:, k] <= LIM)
    ganho_v1.append(pop[novo].sum()); cov |= novo; chosen.append(best)
aloc["pop_coberta_heuristica_v1"] = np.cumsum(ganho_v1)
aloc.to_csv(R / "tab_alocacao.csv", index=False)
print(aloc.drop(columns="setores_escolhidos").round(2))
RES["alocacao"] = {"limiar_km": LIM, "pop_descoberta": float(dem.sum()),
                   "p5_ganho": float(aloc.loc[4, "pop_coberta_nova"]),
                   "p5_ganho_v1": float(aloc.loc[4, "pop_coberta_heuristica_v1"])}
novas = set_.iloc[sel5][["cd_setor", "pop", "d_pe", "renda_resp_media", "x_orig", "y_orig"]].copy()
novas["pop_coberta_nova"] = [float(pop[(~coberto0) & (Dc[:, np.where(cand == s)[0][0]] <= LIM)].sum()) for s in sel5]
novas.to_csv(R / "tab_novas_ubs.csv", index=False)
# E2SFCA após alocação: cada nova UBS com 3 equipes (mediana atual)
Dnew = np.c_[M["pe"], Dc[:, [np.where(cand == s)[0][0] for s in sel5]]]
A_pos = e2sfca(Dnew, D0, BETA, np.r_[S, np.full(5, 3.0)])
set_["A_pe_pos"] = A_pos
set_["d_pe_pos"] = Dnew.min(1)
RES["alocacao"].update({"pct_pop_gt2_pos": float(100 * pop[set_.d_pe_pos > 2].sum() / P),
                        "gini_A_pos": gini_pond(A_pos), "media_A_pos": wmean(A_pos)})

set_.to_file(D / "setores_resultados.gpkg", driver="GPKG")
json.dump(RES, open(R / "resultados.json", "w"), indent=1, ensure_ascii=False, default=float)
print("ok")

# ------------------------------------- 6b. alocação com foco em equidade
# demanda = só população de setores dos quintis 1–2 de renda (2022) ainda a > 2 km
q12 = set_.cd_setor.isin(df.cd_setor[df.quintil <= 2])
dem2 = np.where((~coberto0) & q12.to_numpy(), pop, 0.0)
idx2 = np.where(dem2 > 0)[0]
a2 = (Dc[idx2] <= LIM).astype(float)
nc, nd = len(cand), len(idx2)
sol = milp(np.r_[np.zeros(nc), -dem2[idx2]],
           constraints=[LinearConstraint(np.c_[-a2, np.eye(nd)], -np.inf, 0),
                        LinearConstraint(np.r_[np.ones(nc), np.zeros(nd)][None, :], 5, 5)],
           integrality=np.r_[np.ones(nc), np.zeros(nd)], bounds=Bounds(0, 1), options={"time_limit": 120})
sel_eq = cand[np.where(sol.x[:nc] > 0.5)[0]]
cov_eq = np.zeros(len(set_), bool)
for s_ in sel_eq:
    cov_eq |= (~coberto0) & (Dc[:, np.where(cand == s_)[0][0]] <= LIM)
cov_ot = np.zeros(len(set_), bool)
for s_ in sel5:
    cov_ot |= (~coberto0) & (Dc[:, np.where(cand == s_)[0][0]] <= LIM)
RES["alocacao"]["equidade"] = {
    "pop_q12_descoberta": float(dem2.sum()),
    "otimo_total_ganho": float(pop[cov_ot].sum()), "otimo_q12_ganho": float(pop[cov_ot & q12.to_numpy()].sum()),
    "equidade_total_ganho": float(pop[cov_eq].sum()), "equidade_q12_ganho": float(pop[cov_eq & q12.to_numpy()].sum()),
    "setores_equidade": list(set_.cd_setor.iloc[sel_eq])}
set_[["x_orig", "y_orig"]].iloc[sel_eq].assign(cd_setor=set_.cd_setor.iloc[sel_eq]).to_csv(R / "tab_novas_ubs_equidade.csv", index=False)
RES["desertos_por_quintil_pop"] = {int(k): float(g["pop"][g.d_pe > 2].sum()) for k, g in df.groupby("quintil")}
RES["lisa_bb_renda_media"] = float(np.average(sp.renda_resp_media[(sp.lisa == "Baixo-Baixo") & sp.renda_resp_media.notna()],
                                              weights=sp["pop"][(sp.lisa == "Baixo-Baixo") & sp.renda_resp_media.notna()]))
RES["renda_media_municipal"] = float(np.average(df.renda_resp_media, weights=df["pop"]))
json.dump(RES, open(R / "resultados.json", "w"), indent=1, ensure_ascii=False, default=float)
print("equidade:", RES["alocacao"]["equidade"], RES["desertos_por_quintil_pop"], RES["lisa_bb_renda_media"], RES["renda_media_municipal"], RES["spearman_renda_razao"])
