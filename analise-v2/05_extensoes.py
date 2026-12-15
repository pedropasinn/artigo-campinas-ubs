"""Etapa 5 — extensões pedidas na revisão.

A. População dependente do SUS por setor
   p_s = P(plano médico | renda) por um logit cuja inclinação vem da PNS 2019
   (SIDRA 7575, Brasil urbano, por faixa de renda domiciliar per capita) e cujo
   intercepto é calibrado para reproduzir o total de beneficiários de planos
   médico-hospitalares residentes em Campinas (ANS, dez/2025).
   pop_sus = pop · (1 − p_s). Refaz distâncias, E2SFCA, concentração e MCLP.

B. Validação com internações por condições sensíveis à atenção primária (ICSAP,
   Portaria SAS/MS 221/2008), SIH/SUS 2023–2024, residentes em Campinas.
   CEP de residência → setores pela distribuição dos endereços do CNEFE 2022.
   Razão de internação padronizada (RIP) por idade, com denominador SUS-dependente;
   controle negativo: internações clínicas não-ICSAP.
"""
from pathlib import Path
import json, tempfile, os
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy import stats
from scipy.optimize import brentq, milp, LinearConstraint, Bounds
from scipy.special import expit, logit
import statsmodels.api as sm
import libpysal
from esda.moran import Moran

H = Path(__file__).resolve().parent
D, R = H / "dados", H / "resultados"
RAW = H.parent / "dados" / "raw"
EXT = D / "ext"; EXT.mkdir(exist_ok=True)
RES = json.load(open(R / "resultados.json"))
OUT = {}

s = gpd.read_file(D / "setores_resultados.gpkg")
ubs = gpd.read_file(D / "ubs.gpkg")
pop = s["pop"].to_numpy(float); P = pop.sum(); povo = pop > 0
S = ubs["equipes"].to_numpy(float)
Mpe = np.load(D / "dist_pe.npy") / 1000


def wmean(x, w):
    m = ~np.isnan(x) & (w > 0)
    return float(np.average(x[m], weights=w[m]))


def gini_pond(x, w):
    m = (w > 0) & ~np.isnan(x)
    x, w = x[m], w[m]
    o = np.argsort(x); x, w = x[o], w[o]
    cw = np.cumsum(w) / w.sum(); cx = np.cumsum(x * w) / (x * w).sum()
    return float(1 - np.sum((cx[1:] + cx[:-1]) * np.diff(cw)) - cx[0] * cw[0])


def conc_index(y, rank_var, w):
    o = np.argsort(rank_var); y, w = y[o], w[o]
    r = (np.cumsum(w) - w / 2) / w.sum()
    mu = np.average(y, weights=w)
    return float(2 * np.average((y - mu) * (r - np.average(r, weights=w)), weights=w) / mu)


def e2sfca(Dm, demand, supply, d0=2.0, beta=1.0):
    W = np.exp(-beta * (Dm / d0) ** 2); W[Dm > d0] = 0.0
    dem = (demand[:, None] * W).sum(0)
    Rj = np.divide(supply, dem, out=np.zeros_like(supply), where=dem > 0)
    return (W * Rj[None, :]).sum(1) * 1e4


# quintis de renda (mesma regra da etapa 3)
temr = povo & s.renda_resp_media.notna().to_numpy()
o = np.argsort(s.renda_resp_media.to_numpy()[temr])
cw = np.cumsum(pop[temr][o]) / pop[temr].sum()
qq = np.empty(temr.sum(), int); qq[o] = np.clip(np.ceil(cw * 5 - 1e-9), 1, 5)
s["quintil"] = 0; s.loc[temr, "quintil"] = qq
quintil = s.quintil.to_numpy()

# =============================================================== A. SUS-dependência
pns = json.load(open(RAW / "pns" / "sidra_7575_plano_medico_renda.json"))
v = next(x for x in pns if x["id"] == "10908")
mid = {"Sem rendimento até 1/4 do salário mínimo": 0.125, "Mais de 1/4 a 1/2 do salário mínimo": 0.375,
       "Mais de 1/2 a 1 salário mínimo": 0.75, "Mais de 1 a 2 salários mínimos": 1.5,
       "Mais de 2 a 3 salários mínimos": 2.5, "Mais de 3 a 5 salários mínimos": 4.0,
       "Mais de 5 salários mínimos": 7.5}
xs, ys = [], []
for r_ in v["resultados"]:
    cat = list(r_["classificacoes"][0]["categoria"].values())[0]
    for se in r_["series"]:
        if se["localidade"]["nome"] == "Brasil" and cat in mid:
            xs.append(np.log(mid[cat])); ys.append(logit(float(se["serie"]["2019"]) / 100))
b_pns, a_pns = np.polyfit(xs, ys, 1)
OUT["pns_logit"] = {"inclinacao_log_renda_pc": float(b_pns), "intercepto": float(a_pns),
                    "pontos": [[float(np.exp(x)), float(expit(y))] for x, y in zip(xs, ys)]}

ans = pd.read_csv(EXT / "ans_campinas_2025_12.csv", dtype=str) if (EXT / "ans_campinas_2025_12.csv").exists() else None
if ans is None:
    import zipfile
    with zipfile.ZipFile(RAW / "ans" / "pda-024-icb-SP-2025_12.zip") as z:
        it = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str, chunksize=500000)
        ans = pd.concat([c[c.CD_MUNICIPIO == "350950"] for c in it])
    ans.to_csv(EXT / "ans_campinas_2025_12.csv", index=False)
ans["QT_BENEFICIARIO_ATIVO"] = ans.QT_BENEFICIARIO_ATIVO.astype(int)
N_ANS = int(ans.loc[ans.COBERTURA_ASSIST_PLAN == "Médico-hospitalar", "QT_BENEFICIARIO_ATIVO"].sum())
OUT["ans"] = {"beneficiarios_medico_hospitalar": N_ANS, "pct_pop_2022": 100 * N_ANS / P,
              "competencia": "2025-12"}

SM_2022 = 1212.0
renda = s.renda_resp_media.fillna(s.renda_resp_media[povo].median()).to_numpy()
# renda do responsável por morador (V06004 × nº de responsáveis / moradores em DPP)
mor_por_resp = (s.mor_dpp / s.n_resp).where((s.n_resp > 0) & (s.mor_dpp > 0))
mor_por_resp = mor_por_resp.fillna(s.mor_dpp.sum() / s.n_resp.sum()).to_numpy()
log_ypc = np.log(np.clip(renda / mor_por_resp / SM_2022, 0.02, None))


def cobertura(b, alvo):
    f = lambda d: (pop * expit(a_pns + d + b * log_ypc)).sum() - alvo
    d = brentq(f, -15, 15)
    return expit(a_pns + d + b * log_ypc), d


p_plano, delta = cobertura(b_pns, N_ANS)
OUT["calibracao_delta"] = float(delta)
s["p_plano"] = p_plano
s["pop_sus"] = pop * (1 - p_plano)
pop_sus = s.pop_sus.to_numpy()
Psus = pop_sus.sum()


def resumo_sus(ps, p_pl):
    d = s.d_pe.to_numpy()
    A = e2sfca(Mpe, ps, S)
    q = {int(k): {"pct_sus": float(100 * ps[quintil == k].sum() / pop[quintil == k].sum()),
                  "pop_sus_gt2": float(ps[(quintil == k) & (d > 2)].sum()),
                  "pct_sus_gt2": float(100 * ps[(quintil == k) & (d > 2)].sum() / ps[quintil == k].sum()),
                  "A_sus": wmean(A[quintil == k], ps[quintil == k])}
         for k in range(1, 6)}
    gt2 = ps[d > 2].sum()
    return {
        "pop_sus": float(ps.sum()), "pct_sus": float(100 * ps.sum() / P),
        "pop_sus_gt2_pe": float(gt2), "pct_sus_gt2_pe": float(100 * gt2 / ps.sum()),
        "pop_sus_gt2_euclid": float(ps[s.d_euclid > 2].sum()),
        "pct_sus_gt2_euclid": float(100 * ps[s.d_euclid > 2].sum() / ps.sum()),
        "pop_sus_reclass2": float(ps[(s.d_euclid <= 2) & (d > 2)].sum()),
        "pct_gt2_q12": float(100 * ps[(quintil <= 2) & (quintil > 0) & (d > 2)].sum() / gt2),
        "pct_gt2_q5": float(100 * ps[(quintil == 5) & (d > 2)].sum() / gt2),
        "A_media": wmean(A, ps), "A_gini": gini_pond(A, ps),
        "pct_sus_abaixo_ref": float(100 * ps[A < 1e4 / 3000].sum() / ps.sum()),
        "pct_sus_A_zero": float(100 * ps[A == 0].sum() / ps.sum()),
        "pct_sus_abaixo_metade_ref": float(100 * ps[(A > 0) & (A < 0.5e4 / 3000)].sum() / ps.sum()),
        "CI_dpe": conc_index(d[temr], renda[temr], ps[temr]),
        "CI_A": conc_index(A[temr], renda[temr], ps[temr]),
        "quintis": q, "_A": A,
    }


base = resumo_sus(pop_sus, p_plano)
s["A_sus"] = base.pop("_A")
OUT["sus_base"] = base
sens = {}
for nome, b, alvo in [("inclinacao_x0.5", 0.5 * b_pns, N_ANS), ("inclinacao_x1.5", 1.5 * b_pns, N_ANS),
                      ("alvo_x0.85", b_pns, 0.85 * N_ANS), ("sem_gradiente", 0.0, N_ANS)]:
    pp, _ = cobertura(b, alvo)
    r_ = resumo_sus(pop * (1 - pp), pp); r_.pop("_A")
    sens[nome] = {k: r_[k] for k in ["pct_sus", "pct_sus_gt2_pe", "pct_gt2_q12", "pct_gt2_q5",
                                     "A_media", "pct_sus_abaixo_ref", "CI_dpe", "CI_A"]}
OUT["sus_sensibilidade"] = sens
# bootstrap do IC de concentração (SUS)
rng = np.random.default_rng(20261207)
idx = np.where(temr)[0]
bt = {"d": [], "A": []}
for _ in range(499):
    b_ = rng.choice(idx, len(idx), replace=True)
    bt["d"].append(conc_index(s.d_pe.to_numpy()[b_], renda[b_], pop_sus[b_]))
    bt["A"].append(conc_index(s.A_sus.to_numpy()[b_], renda[b_], pop_sus[b_]))
OUT["sus_base"]["CI_dpe_IC95"] = [float(np.percentile(bt["d"], 2.5)), float(np.percentile(bt["d"], 97.5))]
OUT["sus_base"]["CI_A_IC95"] = [float(np.percentile(bt["A"], 2.5)), float(np.percentile(bt["A"], 97.5))]
print(json.dumps({k: v for k, v in OUT.items()}, indent=1, default=float)[:3000])

# --- MCLP com demanda SUS-dependente
Dc = np.load(D / "dist_candidatos.npy")
cand = np.where(povo & (s.d_pe.to_numpy() > 1.0))[0]
assert Dc.shape[1] == len(cand)
LIM = 2.0
coberto0 = s.d_pe.to_numpy() <= LIM


def mclp(dem, p_=5):
    di = np.where(dem > 0)[0]
    a = (Dc[di] <= LIM).astype(float); nc, nd = len(cand), len(di)
    sol = milp(np.r_[np.zeros(nc), -dem[di]],
               constraints=[LinearConstraint(np.c_[-a, np.eye(nd)], -np.inf, 0),
                            LinearConstraint(np.r_[np.ones(nc), np.zeros(nd)][None, :], p_, p_)],
               integrality=np.r_[np.ones(nc), np.zeros(nd)], bounds=Bounds(0, 1), options={"time_limit": 180})
    sel = cand[np.where(sol.x[:nc] > 0.5)[0]]
    cov = np.zeros(len(s), bool)
    for c in sel:
        cov |= (~coberto0) & (Dc[:, np.where(cand == c)[0][0]] <= LIM)
    return sel, cov


q12 = (quintil >= 1) & (quintil <= 2)
sel_sus, cov_sus = mclp(np.where(~coberto0, pop_sus, 0.0))
sel_tot = s.cd_setor.isin(json.load(open(R / "resultados.json"))["alocacao"]["equidade"]["setores_equidade"])  # noqa (só p/ referência)
otimo = pd.read_csv(R / "tab_novas_ubs.csv", dtype={"cd_setor": str}).cd_setor
cov_ot = np.zeros(len(s), bool)
for c in s.index[s.cd_setor.isin(otimo)]:
    cov_ot |= (~coberto0) & (Dc[:, np.where(cand == c)[0][0]] <= LIM)
OUT["mclp_sus"] = {
    "sus_descoberto": float(pop_sus[~coberto0].sum()),
    "otimo_sus_ganho_sus": float(pop_sus[cov_sus].sum()), "otimo_sus_ganho_pop": float(pop[cov_sus].sum()),
    "otimo_sus_ganho_q12": float(pop[cov_sus & q12].sum()),
    "otimo_pop_ganho_sus": float(pop_sus[cov_ot].sum()), "otimo_pop_ganho_q12": float(pop[cov_ot & q12].sum()),
    "setores_sus": list(s.cd_setor.iloc[sel_sus]), "mesmos_locais_que_otimo_pop": int(s.cd_setor.iloc[sel_sus].isin(otimo).sum()),
}
print("MCLP SUS:", {k: v for k, v in OUT["mclp_sus"].items() if k != "setores_sus"})

# =============================================================== B. ICSAP (SIH 2023–2024)
ICSAP = {  # Portaria SAS/MS nº 221, de 17/04/2008 — grupos e CID-10
    1: "A33-A37 A95 B16 B05-B06 B26 G000 A170 A19 A150-A153 A160-A162 A154-A159 A163-A169 A171-A179 A18 I00-I02 A51-A53 B50-B54 B77",
    2: "E86 A00-A09", 3: "D50", 4: "E40-E46 E50-E64", 5: "H66 J00-J03 J06 J31",
    6: "J13-J14 J153-J154 J158-J159 J181", 7: "J45-J46", 8: "J20-J21 J40-J44 J47", 9: "I10-I11",
    10: "I20", 11: "I50 J81", 12: "I63-I67 I69 G45-G46", 13: "E10-E14", 14: "G40-G41",
    15: "N10-N12 N30 N34 N390", 16: "A46 L01-L04 L08", 17: "N70-N73 N75-N76", 18: "K25-K28 K920-K922",
    19: "O23 A50 P350",
}


def _expande(spec):
    out = []
    for tok in spec.split():
        if "-" in tok:
            a, b = tok.split("-")
            out.append((a, b))
        else:
            out.append((tok, tok))
    return out


FAIXAS = [(c, g) for g, spec in ICSAP.items() for c in _expande(spec)]


def grupo_icsap(cid):
    cid = (cid or "").strip().upper()
    for (a, b), g in FAIXAS:
        n = len(a)
        if a <= cid[:n] <= b:
            return g
    return 0


sih_cache = EXT / "sih_campinas_2023_2024.csv"
if not sih_cache.exists():
    import pyreaddbc
    from dbfread import DBF
    rows = []
    for f in sorted((RAW / "sih").glob("RDSP2[34]*.dbc")):
        tmp = tempfile.mktemp(suffix=".dbf"); pyreaddbc.dbc2dbf(str(f), tmp)
        for r_ in DBF(tmp, encoding="latin1"):
            if r_["MUNIC_RES"] == "350950":
                rows.append({k: r_[k] for k in ["N_AIH", "IDENT", "CEP", "IDADE", "COD_IDADE", "SEXO",
                                                 "DIAG_PRINC", "CAR_INT", "DT_INTER", "ANO_CMPT", "MES_CMPT"]})
        os.remove(tmp)
    pd.DataFrame(rows).to_csv(sih_cache, index=False)
sih = pd.read_csv(sih_cache, dtype=str)
n_bruto = len(sih)
sih = sih[sih.IDENT == "1"].drop_duplicates("N_AIH")
sih["ano_int"] = sih.DT_INTER.str[:4]
sih = sih[sih.ano_int.isin(["2023", "2024"])]
idade = sih.IDADE.astype(int)
sih["idade"] = np.where(sih.COD_IDADE == "4", idade, np.where(sih.COD_IDADE == "5", 100 + idade, 0))
sih["icsap"] = sih.DIAG_PRINC.map(grupo_icsap)
cap = sih.DIAG_PRINC.str[0]
# controle negativo: internações clínicas não-ICSAP (exclui gravidez/parto, causas externas, perinatais)
sih["controle"] = (sih.icsap == 0) & ~cap.isin(["O", "S", "T", "V", "W", "X", "Y", "Z", "P"])
FX = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 200]
sih["fx"] = np.searchsorted(FX, sih.idade.to_numpy(), side="right") - 1
OUT["sih"] = {"aih_brutas_residentes": int(n_bruto), "aih_tipo1_2023_2024": int(len(sih)),
              "icsap": int((sih.icsap > 0).sum()), "pct_icsap": float(100 * (sih.icsap > 0).mean()),
              "controle_nao_icsap": int(sih.controle.sum()),
              "icsap_por_grupo": {int(k): int(v) for k, v in sih.loc[sih.icsap > 0, "icsap"].value_counts().items()}}

# CEP → setores (endereços residenciais do CNEFE)
cep_cache = EXT / "cep_setor_pesos.csv"
if not cep_cache.exists():
    cn = pd.read_csv(RAW / "ibge2022" / "3509502_CAMPINAS.csv", sep=";", dtype=str,
                     usecols=["CEP", "COD_ESPECIE", "LATITUDE", "LONGITUDE", "NV_GEO_COORD"])
    cn = cn[cn.COD_ESPECIE.isin(["1", "2"]) & cn.NV_GEO_COORD.isin(["1", "2", "3", "4", "5", "6"])]
    pt = gpd.GeoDataFrame(cn[["CEP"]], geometry=gpd.points_from_xy(cn.LONGITUDE.astype(float), cn.LATITUDE.astype(float)),
                          crs=4674).to_crs(s.crs)
    j = gpd.sjoin(pt, s[["cd_setor", "geometry"]], predicate="within", how="inner")
    w = j.groupby(["CEP", "cd_setor"]).size().rename("n").reset_index()
    w["peso"] = w.n / w.groupby("CEP").n.transform("sum")
    w.to_csv(cep_cache, index=False)
cepw = pd.read_csv(cep_cache, dtype={"CEP": str, "cd_setor": str})
sih["CEP"] = sih.CEP.str.zfill(8)
sih["cep_ok"] = sih.CEP.isin(cepw.CEP)
OUT["sih"]["pct_cep_localizado"] = float(100 * sih.cep_ok.mean())
OUT["sih"]["pct_cep_localizado_icsap"] = float(100 * sih.loc[sih.icsap > 0, "cep_ok"].mean())
OUT["sih"]["ceps_unicos_setor"] = float(100 * (cepw.groupby("CEP").peso.max() > 0.999).mean())

ok = sih[sih.cep_ok]
alvo = {"icsap": ok[ok.icsap > 0], "controle": ok[ok.controle]}
obs = {}
for k, g in alvo.items():
    m = g[["CEP"]].merge(cepw, on="CEP")
    obs[k] = m.groupby("cd_setor").peso.sum()
    s[f"O_{k}"] = s.cd_setor.map(obs[k]).fillna(0.0).to_numpy()

# idade por setor (Censo 2022, demografia); setores com sigilo: estrutura municipal
dem = pd.read_csv(RAW / "ibge2022" / "Agregados_por_setores_demografia_BR.csv", sep=";", dtype=str, encoding="latin1")
dem = dem[dem.CD_setor.str.startswith("3509502")].set_index("CD_setor")
cols = [f"V010{i}" for i in range(31, 42)]
age = dem[cols].apply(pd.to_numeric, errors="coerce").reindex(s.cd_setor)
estr_mun = age.sum() / age.sum().sum()
falta = age.isna().any(axis=1).to_numpy() | (age.sum(axis=1).to_numpy() == 0)
agem = age.to_numpy(float).copy()
agem[falta] = pop[falta, None] * estr_mun.to_numpy()[None, :]
agem = agem * np.divide(pop, agem.sum(1), out=np.zeros_like(pop), where=agem.sum(1) > 0)[:, None]
OUT["sih"]["setores_idade_imputada"] = int((falta & povo).sum())
FX_CENSO = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70]  # 11 faixas = FX
den_sus = (agem * (1 - p_plano)[:, None])  # pessoas SUS-dependentes por faixa (cobertura igual entre idades no setor)
ANOS = 2.0
for k, g in alvo.items():
    cnt = g.fx.value_counts().reindex(range(11), fill_value=0).to_numpy(float)
    taxa = cnt / den_sus.sum(0) / ANOS  # por pessoa-ano SUS-dependente
    s[f"E_{k}"] = (den_sus * taxa[None, :]).sum(1) * ANOS
    OUT["sih"][f"taxa_{k}_por_10mil_sus_ano"] = float(1e4 * cnt.sum() / den_sus.sum() / ANOS)
s["RIP_icsap"] = s.O_icsap / s.E_icsap.replace(0, np.nan)
s["RIP_controle"] = s.O_controle / s.E_controle.replace(0, np.nan)


def rip_grupo(mask):
    out = {}
    for k in ["icsap", "controle"]:
        O, E = s.loc[mask, f"O_{k}"].sum(), s.loc[mask, f"E_{k}"].sum()
        lo, hi = stats.chi2.ppf(0.025, 2 * O) / 2, stats.chi2.ppf(0.975, 2 * O + 2) / 2
        out[k] = {"O": float(O), "E": float(E), "RIP": float(O / E), "IC95": [float(lo / E), float(hi / E)]}
    return out


dpe = s.d_pe.to_numpy()
faixas_d = [(0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 99)]
OUT["rip_distancia"] = {f"{a}-{b}": rip_grupo(povo & (dpe > a) & (dpe <= b)) for a, b in faixas_d}
OUT["rip_quintil"] = {int(q): rip_grupo(quintil == q) for q in range(1, 6)}
A_sus = s.A_sus.to_numpy()
tA = np.quantile(A_sus[povo], [0.25, 0.5, 0.75])
OUT["rip_acess"] = {f"Q{i + 1}": rip_grupo(povo & (np.digitize(A_sus, tA) == i)) for i in range(4)}

# --- regressão binomial negativa com offset (setores povoados com renda)
reg = s[temr & (s.E_icsap > 0)].copy()
reg["log_dpe"] = np.log(reg.d_pe)
reg["A10"] = reg.A_sus / 10  # por 10 equipes/10 mil SUS-dep
reg["log_renda"] = np.log(reg.renda_resp_media)
reg["pct_sus"] = 1 - reg.p_plano
# agrupamento para EP: UBS mais próxima pela rede (aprox. de território)
reg["ubs_prox"] = Mpe[reg.index].argmin(1)
modelos = {}
for k in ["icsap", "controle"]:
    for nome, xs_ in [("dist", ["log_dpe"]), ("dist+renda", ["log_dpe", "log_renda"]),
                      ("completo", ["log_dpe", "A10", "log_renda"])]:
        X = sm.add_constant(reg[xs_])
        y = np.round(reg[f"O_{k}"]).astype(int)  # contagens fracionárias por CEP compartilhado → arredondadas
        nb = sm.NegativeBinomial(y, X, offset=np.log(reg[f"E_{k}"])).fit(disp=0, maxiter=200,
                                                                            cov_type="cluster", cov_kwds={"groups": reg.ubs_prox})
        ci = nb.conf_int()
        modelos[f"{k}|{nome}"] = {v_: {"TIR": float(np.exp(nb.params[v_])), "IC95": [float(np.exp(ci.loc[v_, 0])), float(np.exp(ci.loc[v_, 1]))],
                                      "p": float(nb.pvalues[v_])} for v_ in xs_}
        modelos[f"{k}|{nome}"]["alpha"] = float(nb.params["alpha"])
        if k == "icsap" and nome == "completo":
            res_pearson = (y - nb.predict(X, offset=np.log(reg[f"E_{k}"]))) / np.sqrt(nb.predict(X, offset=np.log(reg[f"E_{k}"])))
OUT["nb"] = modelos
wr = libpysal.weights.fuzzy_contiguity(reg.reset_index(drop=True), buffering=True, buffer=2.0, silence_warnings=True)
if wr.islands:
    wr = libpysal.weights.attach_islands(wr, libpysal.weights.KNN.from_array(np.c_[reg.x_orig, reg.y_orig], k=1))
wr.transform = "r"
mres = Moran(res_pearson.to_numpy(), wr, permutations=999)
OUT["nb_moran_residuos_icsap"] = {"I": float(mres.I), "p_sim": float(mres.p_sim)}
OUT["nb_n"] = int(len(reg))
# RIP suavizada (bayes empírico global) para o mapa
O_, E_ = s.O_icsap.to_numpy(), s.E_icsap.to_numpy()
mE = (E_ > 0) & povo
r_ = O_[mE].sum() / E_[mE].sum()
v_ = max(np.average((O_[mE] / E_[mE] - r_) ** 2, weights=E_[mE]) - r_ / E_[mE].mean(), 1e-6)
wsh = v_ / (v_ + r_ / np.where(E_ > 0, E_, np.nan))
s["RIP_icsap_be"] = wsh * (O_ / np.where(E_ > 0, E_, np.nan)) + (1 - wsh) * r_

for k, v in OUT["rip_distancia"].items():
    print("dist", k, {kk: round(vv["RIP"], 3) for kk, vv in v.items()})
for k, v in OUT["rip_quintil"].items():
    print("quintil", k, {kk: round(vv["RIP"], 3) for kk, vv in v.items()})
print(json.dumps(OUT["nb"], indent=1)); print(OUT["sih"]); print(OUT["nb_moran_residuos_icsap"])

s.drop(columns=["quintil"]).to_file(D / "setores_extensoes.gpkg", driver="GPKG")
json.dump(OUT, open(R / "resultados_extensoes.json", "w"), indent=1, ensure_ascii=False, default=float)
print("ok")
