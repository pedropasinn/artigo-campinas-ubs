"""Etapa 1 — base de dados da revisão (v2).

Saídas em analise-v2/dados/:
  setores.gpkg   setores 2022 de Campinas com população, domicílios e renda (Censo 2022),
                 ponto de origem ponderado pelos endereços residenciais (CNEFE 2022)
                 e IVS (IPEA, base 2010) interpolado por área.
  ubs.gpkg       UBS ativas (CNES 12/2025) com nº de equipes de APS (eSF/eAP) ativas.
  ubs_auditoria.csv  diferenças em relação à lista usada na versão 1.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "dados" / "raw"
CNES = BASE / "dados" / "cnes_2025"
OUT = Path(__file__).resolve().parent / "dados"
OUT.mkdir(exist_ok=True)
MUN = "3509502"
CRS = 31983  # SIRGAS 2000 / UTM 23S

# ---------------------------------------------------------------- setores 2022
shp = RAW / "ibge" / "temp_setores" / "SP_setores_CD2022.shp"
set_ = gpd.read_file(shp, where=f"CD_MUN = '{MUN}'").to_crs(CRS)
set_ = set_.rename(columns={"CD_SETOR": "cd_setor"})
set_["cd_setor"] = set_["cd_setor"].astype(str)
print("setores 2022 na malha:", len(set_))

def ler_agregado(arq, cols):
    df = pd.read_csv(arq, sep=";", dtype=str, encoding="latin1", usecols=["CD_SETOR"] + cols)
    df = df[df["CD_SETOR"].str.startswith(MUN)]
    for c in cols:
        df[c] = pd.to_numeric(df[c].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
                              if df[c].str.contains(",").any() else df[c], errors="coerce")
    return df.rename(columns={"CD_SETOR": "cd_setor"})

I22 = RAW / "ibge2022"
bas = ler_agregado(I22 / "Agregados_por_setores_basico_BR.csv", ["v0001", "v0002", "v0007", "v0005"])
bas.columns = ["cd_setor", "pop", "dom_total", "dom_ocupados", "mor_por_dom"]
# a renda usa ponto como separador decimal
ren = pd.read_csv(I22 / "Agregados_por_setores_renda_responsavel_BR.csv", sep=";", dtype=str, encoding="latin1")
ren = ren[ren["CD_SETOR"].str.startswith(MUN)].rename(columns={"CD_SETOR": "cd_setor"})
for c in ["V06001", "V06002", "V06004", "V06006"]:
    ren[c] = pd.to_numeric(ren[c], errors="coerce")
ren = ren[["cd_setor", "V06001", "V06002", "V06004", "V06006"]].rename(columns={
    "V06001": "n_resp", "V06002": "mor_dpp", "V06004": "renda_resp_media", "V06006": "renda_resp_mediana"})

set_ = set_.merge(bas, on="cd_setor", how="left").merge(ren, on="cd_setor", how="left")
set_["pop"] = set_["pop"].fillna(0)
print(f"população total (Censo 2022): {set_['pop'].sum():,.0f}")
print("setores com pop > 0:", (set_["pop"] > 0).sum(), "| com renda:", set_["renda_resp_media"].notna().sum())

# -------------------------------------------- origem ponderada (endereços CNEFE)
cn = pd.read_csv(I22 / "3509502_CAMPINAS.csv", sep=";", dtype=str,
                 usecols=["COD_ESPECIE", "LATITUDE", "LONGITUDE", "NV_GEO_COORD"])
# 1 = domicílio particular, 2 = coletivo; NV_GEO_COORD 1–3 = coordenada do endereço/face
cn = cn[cn["COD_ESPECIE"].isin(["1", "2"]) & cn["NV_GEO_COORD"].isin(["1", "2", "3"])]
cn = gpd.GeoDataFrame(cn, geometry=gpd.points_from_xy(cn.LONGITUDE.astype(float), cn.LATITUDE.astype(float)),
                      crs=4674).to_crs(CRS)
# os códigos de setor do CNEFE (2024) diferem da malha final: associação espacial
cn = gpd.sjoin(cn, set_[["cd_setor", "geometry"]], predicate="within", how="inner")
cn["x"], cn["y"] = cn.geometry.x, cn.geometry.y
orig = cn.groupby("cd_setor").agg(x_res=("x", "mean"), y_res=("y", "mean"), n_end=("x", "size")).reset_index()
set_ = set_.merge(orig, on="cd_setor", how="left")
pos = set_.geometry.representative_point()
cent = set_.geometry.centroid
usa_cnefe = set_["x_res"].notna()
set_["x_orig"] = np.where(usa_cnefe, set_["x_res"], pos.x)
set_["y_orig"] = np.where(usa_cnefe, set_["y_res"], pos.y)
set_["orig_fonte"] = np.where(usa_cnefe, "cnefe", "ponto_interior")
set_["desloc_centroide_m"] = np.hypot(set_["x_orig"] - cent.x, set_["y_orig"] - cent.y)
print("origens via CNEFE:", usa_cnefe.sum(), "| deslocamento mediano vs centroide (m):",
      round(set_.loc[usa_cnefe, "desloc_centroide_m"].median()))

set_ = set_.drop(columns=["AREA_KM2"], errors="ignore")
set_["area_km2"] = set_.geometry.area / 1e6
set_["dens_hab_km2"] = set_["pop"] / set_["area_km2"]

# --------------------------------------------- IVS (IPEA, UDH 2010) por área
udh = gpd.read_file(BASE / "RM_Campinas" / "Shapes_RM Campinas" / "RM_Campinas_UDH_region.shp").to_crs(CRS)
ivs = pd.read_excel(BASE / "RM_Campinas" / "Planilha_RM Campinas" / "atlasivs_dadosbrutos_Campinas.xlsx", sheet_name="UDH")
print("UDH: anos", ivs["ano"].unique(), "| recortes", ivs.get("label_cor", pd.Series()).unique()[:5])
for c in ["label_cor", "label_sexo", "label_sit_dom"]:
    if c in ivs.columns:
        ivs = ivs[ivs[c].astype(str).str.startswith("Total")]
ivs = ivs[ivs["ano"] == 2010][["udh", "ivs"]]
udh["udh"] = pd.to_numeric(udh["UDH_ATLAS"], errors="coerce")
ivs["udh"] = pd.to_numeric(ivs["udh"], errors="coerce")
udh = udh.merge(ivs, on="udh", how="inner")
inter = gpd.overlay(set_[["cd_setor", "geometry"]], udh[["ivs", "geometry"]], how="intersection")
inter["a"] = inter.geometry.area
inter["ivs_a"] = inter["ivs"] * inter["a"]
g = inter.groupby("cd_setor")[["ivs_a", "a"]].sum()
ivs_set = g["ivs_a"] / g["a"]
set_["ivs_2010"] = set_["cd_setor"].map(ivs_set)
print("setores com IVS:", set_["ivs_2010"].notna().sum())

# --------------------------------------------------------------- UBS (CNES)
est = pd.read_csv(CNES / "tbEstabelecimento202512.csv", sep=";", dtype=str, encoding="latin1")
est = est[est["CO_MUNICIPIO_GESTOR"] == MUN[:6]]
eq = pd.read_csv(CNES / "tbEquipe202512.csv", sep=";", dtype=str, encoding="latin1")
eq = eq[(eq["CO_MUNICIPIO"] == MUN[:6]) & (eq["DT_DESATIVACAO"].fillna("") == "")]
APS = {"70": "eSF", "76": "eAP"}
eq_aps = eq[eq["TP_EQUIPE"].isin(APS)]
n_esf = eq_aps[eq_aps.TP_EQUIPE == "70"].groupby("CO_UNIDADE").size()
n_eap = eq_aps[eq_aps.TP_EQUIPE == "76"].groupby("CO_UNIDADE").size()

ubs = est[est["TP_UNIDADE"].isin(["01", "02"]) & (est["CO_MOTIVO_DESAB"].fillna("") == "")].copy()
ubs["n_esf"] = ubs["CO_UNIDADE"].map(n_esf).fillna(0).astype(int)
ubs["n_eap"] = ubs["CO_UNIDADE"].map(n_eap).fillna(0).astype(int)
ubs["equipes"] = ubs["n_esf"] + ubs["n_eap"]
ubs["publica"] = ubs["CO_NATUREZA_JUR"].fillna("").str.startswith("1")
print("estab. tipo 01/02 ativos:", len(ubs), "| públicos:", ubs.publica.sum(),
      "| com equipe APS:", (ubs.equipes > 0).sum(), "| equipes:", ubs.equipes.sum())
# critério: UBS do SUS = tipo 01/02, com ao menos uma eSF/eAP ativa.
# Em dez./2025 todas as 69 resultantes têm natureza jurídica pública (campo `publica`);
# os 3 estabelecimentos tipo 01/02 ativos sem eSF/eAP são unidades prisionais.
ubs = ubs[ubs["equipes"] > 0].copy()
ubs["lat"] = pd.to_numeric(ubs["NU_LATITUDE"], errors="coerce")
ubs["lon"] = pd.to_numeric(ubs["NU_LONGITUDE"], errors="coerce")
print("UBS sem coordenada:", ubs.lat.isna().sum())
ubs = gpd.GeoDataFrame(ubs, geometry=gpd.points_from_xy(ubs.lon, ubs.lat), crs=4674).to_crs(CRS)
lim = set_.dissolve().geometry.iloc[0]
fora = ~ubs.within(lim.buffer(200))
print("UBS fora do município (coordenada suspeita):", fora.sum(), ubs.loc[fora, "NO_FANTASIA"].tolist())
ubs = ubs[["CO_CNES", "NO_FANTASIA", "NO_BAIRRO", "TP_UNIDADE", "n_esf", "n_eap", "equipes", "publica", "geometry"]]
ubs.columns = ["cnes", "nome", "bairro", "tp_unidade", "n_esf", "n_eap", "equipes", "publica", "geometry"]

# auditoria vs lista da v1
v1 = gpd.read_file(BASE / "dados" / "processed" / "ubs_campinas.geojson")
a = set(ubs.cnes); b = set(v1.cnes.astype(str).str.zfill(7))
aud = pd.DataFrame({"cnes": sorted(a | b)})
aud["na_v2"] = aud.cnes.isin(a); aud["na_v1"] = aud.cnes.isin(b)
nm = dict(zip(ubs.cnes, ubs.nome)); nm.update({k: v for k, v in zip(v1.cnes.astype(str).str.zfill(7), v1.nome) if k not in nm})
aud["nome"] = aud.cnes.map(nm)
aud["equipes_v2"] = aud.cnes.map(dict(zip(ubs.cnes, ubs.equipes)))
aud["capacidade_v1"] = aud.cnes.map(dict(zip(v1.cnes.astype(str).str.zfill(7), v1.capacidade)))
aud.to_csv(OUT / "ubs_auditoria.csv", index=False)
print(f"UBS v2: {len(a)} | v1: {len(b)} | só v2: {len(a-b)} | só v1: {len(b-a)}")

set_.to_file(OUT / "setores.gpkg", driver="GPKG")
ubs.to_file(OUT / "ubs.gpkg", driver="GPKG")
print("ok")
