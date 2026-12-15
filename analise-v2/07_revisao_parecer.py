"""Etapa 7 — respostas ao parecer independente (dez./2026).

1. Intervalos por bootstrap espacial em blocos: os blocos são as áreas da UBS mais
   próxima pela rede a pé (69 blocos), em vez de setores independentes.
2. Incerteza do modelo de plano de saúde propagada: em cada réplica, os percentuais
   da PNS por faixa são sorteados a partir dos seus IC 95% (normal na escala logit),
   a inclinação é reestimada, o total da ANS é sorteado entre 85% e 100% (vínculos
   duplicados) e o intercepto é recalibrado.
3. ICSAP: IC da razão ICSAP/controle por quintil e faixa de distância (mesmo bootstrap).
4. Diagnósticos pedidos: Gini do E2SFCA sem zeros, composição do LISA Baixo-Baixo por
   quintil, impactos diretos/indiretos/totais do SDM, Moran dos resíduos do SDM,
   tamanho dos componentes de W.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy import stats
import libpysal
import spreg
from esda.moran import Moran

H = Path(__file__).resolve().parent
D, R = H / "dados", H / "resultados"
RAW = H.parent / "dados" / "raw"
rng = np.random.default_rng(20261207)
OUT = {}
B = 999

s = gpd.read_file(D / "setores_extensoes.gpkg")
ubs = gpd.read_file(D / "ubs.gpkg")
EXT = json.load(open(R / "resultados_extensoes.json"))
pop = s["pop"].to_numpy(float); povo = pop > 0
S = ubs["equipes"].to_numpy(float)
Mpe = np.load(D / "dist_pe.npy") / 1000
bloco = Mpe.argmin(1)
s["bloco"] = bloco
temr = povo & s.renda_resp_media.notna().to_numpy()
renda = s.renda_resp_media.fillna(s.renda_resp_media[povo].median()).to_numpy()
dpe = s.d_pe.to_numpy(); deu = s.d_euclid.to_numpy(); A_pe = s.A_pe.to_numpy()

o = np.argsort(renda[temr]); cw = np.cumsum(pop[temr][o]) / pop[temr].sum()
qq = np.empty(temr.sum(), int); qq[o] = np.clip(np.ceil(cw * 5 - 1e-9), 1, 5)
quintil = np.zeros(len(s), int); quintil[temr] = qq


def conc_index(y, rank_var, w):
    o = np.argsort(rank_var); y, w = y[o], w[o]
    r = (np.cumsum(w) - w / 2) / w.sum()
    mu = np.average(y, weights=w)
    return float(2 * np.average((y - mu) * (r - np.average(r, weights=w)), weights=w) / mu)


def gini_pond(x, w):
    m = (w > 0) & ~np.isnan(x)
    x, w = x[m], w[m]
    o = np.argsort(x); x, w = x[o], w[o]
    cw = np.cumsum(w) / w.sum(); cx = np.cumsum(x * w) / (x * w).sum()
    return float(1 - np.sum((cx[1:] + cx[:-1]) * np.diff(cw)) - cx[0] * cw[0])


def e2sfca(Dm, demand, supply, d0=2.0, beta=1.0):
    W = np.exp(-beta * (Dm / d0) ** 2); W[Dm > d0] = 0.0
    dem = (demand[:, None] * W).sum(0)
    Rj = np.divide(supply, dem, out=np.zeros_like(supply), where=dem > 0)
    return (W * Rj[None, :]).sum(1) * 1e4


# ---------------- modelo de cobertura com incerteza
pns = json.load(open(RAW / "pns" / "sidra_7575_plano_medico_renda.json"))
mid = {"Sem rendimento até 1/4 do salário mínimo": 0.125, "Mais de 1/4 a 1/2 do salário mínimo": 0.375,
       "Mais de 1/2 a 1 salário mínimo": 0.75, "Mais de 1 a 2 salários mínimos": 1.5,
       "Mais de 2 a 3 salários mínimos": 2.5, "Mais de 3 a 5 salários mínimos": 4.0,
       "Mais de 5 salários mínimos": 7.5}
val = {}
for v in pns:
    for r_ in v["resultados"]:
        cat = list(r_["classificacoes"][0]["categoria"].values())[0]
        for se in r_["series"]:
            if se["localidade"]["nome"] == "Brasil" and cat in mid:
                val.setdefault(cat, {})[v["id"]] = float(se["serie"]["2019"]) / 100
cats = list(mid)
xs = np.log([mid[c] for c in cats])
pt = np.array([val[c]["10908"] for c in cats])
se_logit = (logit(np.array([val[c]["10910"] for c in cats])) - logit(np.array([val[c]["10909"] for c in cats]))) / (2 * 1.96)
N_ANS = EXT["ans"]["beneficiarios_medico_hospitalar"]
mor_por_resp = (s.mor_dpp / s.n_resp).where((s.n_resp > 0) & (s.mor_dpp > 0))
mor_por_resp = mor_por_resp.fillna(s.mor_dpp.sum() / s.n_resp.sum()).to_numpy()
log_ypc = np.log(np.clip(renda / mor_por_resp / 1212.0, 0.02, None))


def cobertura(yl, alvo):
    b, a = np.polyfit(xs, yl, 1)
    d = brentq(lambda d: (pop * expit(a + d + b * log_ypc)).sum() - alvo, -15, 15)
    return expit(a + d + b * log_ypc), b


p_base, b_base = cobertura(logit(pt), N_ANS)
OUT["b_base"] = float(b_base)

# ---------------- bootstrap em blocos (+ incerteza do modelo de cobertura)
blocos = np.unique(bloco[povo])
idx_bloco = {b: np.where((bloco == b) & povo)[0] for b in blocos}
O_ic, E_ic = s.O_icsap.to_numpy(), s.E_icsap.to_numpy()
O_ct, E_ct = s.O_controle.to_numpy(), s.E_controle.to_numpy()
faixas_d = [(0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 99)]
reg_d = [(dpe > a) & (dpe <= b) & povo for a, b in faixas_d]


# E_s foi calculado com (1-p_base); para redistribuir a incerteza, usamos E/(1-p_base) × (1-p*)
E_ic0 = E_ic / (1 - s.p_plano.to_numpy()); E_ct0 = E_ct / (1 - s.p_plano.to_numpy())
reps = {k: [] for k in ["CI_dpe", "CI_deu", "CI_A", "CI_dpe_sus", "CI_A_sus", "b", "pct_gt2_q12_sus", "Aq1_sus"]}
rat = []
for it in range(B):
    bs = rng.choice(blocos, len(blocos), replace=True)
    ii = np.concatenate([idx_bloco[b] for b in bs])
    jj = ii[temr[ii]]
    reps["CI_dpe"].append(conc_index(dpe[jj], renda[jj], pop[jj]))
    reps["CI_deu"].append(conc_index(deu[jj], renda[jj], pop[jj]))
    reps["CI_A"].append(conc_index(A_pe[jj], renda[jj], pop[jj]))
    # incerteza do modelo de cobertura
    yl = logit(pt) + rng.normal(0, se_logit)
    pp, bb = cobertura(yl, rng.uniform(0.85, 1.0) * N_ANS)
    ps = pop * (1 - pp)
    A_s = e2sfca(Mpe, ps, S)
    reps["b"].append(bb)
    reps["CI_dpe_sus"].append(conc_index(dpe[jj], renda[jj], ps[jj]))
    reps["CI_A_sus"].append(conc_index(A_s[jj], renda[jj], ps[jj]))
    longe = (dpe[ii] > 2)
    reps["pct_gt2_q12_sus"].append(100 * ps[ii][longe & (quintil[ii] >= 1) & (quintil[ii] <= 2)].sum() / ps[ii][longe].sum())
    reps["Aq1_sus"].append(np.average(A_s[ii][quintil[ii] == 1], weights=ps[ii][quintil[ii] == 1]))
    # razões ICSAP/controle (contagens por bloco reamostradas)
    w = np.zeros(len(s)); np.add.at(w, ii, 1.0)  # peso de frequência
    rat.append([((O_ic * w)[m].sum() / (E_ic0 * w * (1 - pp))[m].sum()) / ((O_ct * w)[m].sum() / (E_ct0 * w * (1 - pp))[m].sum())
                for m in [quintil == k for k in range(1, 6)] + reg_d])
ic = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
OUT["bootstrap_blocos"] = {"B": B, "n_blocos": int(len(blocos)),
                           **{k: {"IC95": ic(v), "p_pos": float(np.mean(np.array(v) > 0))} for k, v in reps.items()}}
rat = np.array(rat)
pont = [((O_ic)[m].sum() / (E_ic)[m].sum()) / ((O_ct)[m].sum() / (E_ct)[m].sum())
        for m in [quintil == k for k in range(1, 6)] + reg_d]
nomes = [f"Q{k}" for k in range(1, 6)] + [f"{a}-{b}" for a, b in faixas_d]
OUT["razao_icsap_controle"] = {n: {"razao": float(p_), "IC95": ic(rat[:, i])} for i, (n, p_) in enumerate(zip(nomes, pont))}
# tendência: razão Q5/Q1 e (>2 km)/(até 0,5 km)
OUT["razao_icsap_controle"]["Q5_sobre_Q1"] = {"razao": float(pont[4] / pont[0]), "IC95": ic(rat[:, 4] / rat[:, 0])}
OUT["razao_icsap_controle"]["longe_sobre_perto"] = {"razao": float(pont[9] / pont[5]), "IC95": ic(rat[:, 9] / rat[:, 5])}
print(json.dumps(OUT, indent=1)[:4000])

# ---------------- diagnósticos
A_sus = s.A_sus.to_numpy(); ps0 = s.pop_sus.to_numpy()
OUT["gini_sem_zeros"] = {"A_pe": gini_pond(np.where(A_pe > 0, A_pe, np.nan), pop),
                         "A_euclid": gini_pond(np.where(s.A_euclid > 0, s.A_euclid, np.nan), pop),
                         "A_sus": gini_pond(np.where(A_sus > 0, A_sus, np.nan), ps0)}
bb = (s.lisa == "Baixo-Baixo").to_numpy()
OUT["lisa_bb_quintis_pop"] = {int(k): float(pop[bb & (quintil == k)].sum()) for k in range(0, 6)}
OUT["lisa_bb_pct_q45"] = float(100 * pop[bb & (quintil >= 4)].sum() / pop[bb].sum())
OUT["identidade_e2sfca"] = {"soma_PA_sobre_S": float((pop * A_pe).sum() / 1e4 / S.sum())}

# SDM: impactos e resíduos
from pyproj import Transformer
sp = s[povo].reset_index(drop=True)
reg = sp[sp.renda_resp_media.notna()].reset_index(drop=True)
wr = libpysal.weights.fuzzy_contiguity(reg, buffering=True, buffer=2.0, silence_warnings=True)
if wr.islands:
    wr = libpysal.weights.attach_islands(wr, libpysal.weights.KNN.from_array(np.c_[reg.x_orig, reg.y_orig], k=1))
comp = pd.Series(wr.component_labels).value_counts()
OUT["W_componentes"] = [int(c) for c in comp.values]
wr.transform = "r"
cx, cy = Transformer.from_crs(4326, 31983, always_xy=True).transform(-47.0608, -22.9056)
reg["log_renda"] = np.log(reg.renda_resp_media)
reg["log_dens"] = np.log1p(reg.dens_hab_km2)
reg["dist_centro"] = np.hypot(reg.x_orig - cx, reg.y_orig - cy) / 1000
reg["rural"] = (reg.SITUACAO == "Rural").astype(float)
xs_ = ["log_renda", "log_dens", "dist_centro", "rural"]
X = reg[xs_].to_numpy(); y = np.log(reg[["d_pe"]].to_numpy())
sdm = spreg.ML_Lag(y, X, w=wr, slx_lags=1, name_y="log_dist_pe", name_x=xs_)
rho = float(sdm.rho); bvec = sdm.betas.flatten()
names = sdm.name_x
Wd = wr.full()[0]
n = Wd.shape[0]
Inv = np.linalg.inv(np.eye(n) - rho * Wd)
imp = {}
# simulação de Monte Carlo dos impactos (LeSage & Pace), a partir da distribuição assintótica
vm = np.asarray(sdm.vm)
k_lr, k_wlr = names.index("log_renda"), names.index("W_log_renda")
tot = (bvec[k_lr] + bvec[k_wlr]) / (1 - rho)
dirv = float(np.mean(np.diag(Inv @ (bvec[k_lr] * np.eye(n) + bvec[k_wlr] * Wd))))
imp = {"direto": dirv, "indireto": float(tot - dirv), "total": float(tot),
       "beta_log_renda": float(bvec[k_lr]), "theta_W_log_renda": float(bvec[k_wlr]), "rho": rho}
# IC por simulação: sorteia (beta, theta, rho) da normal assintótica
ib = [k_lr, k_wlr, len(bvec) - 1]
mu = bvec[ib]; cov = vm[np.ix_(ib, ib)]
sims = rng.multivariate_normal(mu, cov, 300)
tot_s = (sims[:, 0] + sims[:, 1]) / (1 - sims[:, 2])
ev = np.linalg.eigvals(Wd).real
dir_s = []
for b_, t_, r_ in sims:
    dir_s.append(np.mean((b_ + t_ * ev) / (1 - r_ * ev)))  # traço via autovalores
dir_s = np.array(dir_s)
imp["IC95_direto"] = ic(dir_s); imp["IC95_total"] = ic(tot_s); imp["IC95_indireto"] = ic(tot_s - dir_s)
OUT["sdm_impactos_log_renda"] = imp
res_sdm = Moran(sdm.u.flatten(), wr, permutations=999)
OUT["sdm_moran_residuos"] = {"I": float(res_sdm.I), "p_sim": float(res_sdm.p_sim)}
print(json.dumps({k: OUT[k] for k in ["gini_sem_zeros", "lisa_bb_quintis_pop", "lisa_bb_pct_q45", "identidade_e2sfca",
                                      "W_componentes", "sdm_impactos_log_renda", "sdm_moran_residuos"]}, indent=1))
json.dump(OUT, open(R / "resultados_parecer.json", "w"), indent=1, ensure_ascii=False, default=float)
print("ok")
