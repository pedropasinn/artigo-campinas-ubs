"""Etapa 2 — matrizes de distância setor→UBS (euclidiana, rede a pé, rede viária de carro).

Rede: OpenStreetMap via osmnx, polígono do município + 3 km de buffer
(evita cortar rotas que passam por municípios vizinhos).
Origem de cada setor: média das coordenadas dos endereços residenciais (CNEFE 2022).
Distância = trecho de acesso (origem→nó mais próximo, em linha reta)
          + caminho mínimo na rede (Dijkstra)
          + trecho de saída (nó→UBS).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import osmnx as ox
import networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

D = Path(__file__).resolve().parent / "dados"
CRS = 31983
setores = gpd.read_file(D / "setores.gpkg")
ubs = gpd.read_file(D / "ubs.gpkg")
orig = np.c_[setores.x_orig, setores.y_orig]
dest = np.c_[ubs.geometry.x, ubs.geometry.y]

lim = setores.dissolve().geometry.iloc[0].buffer(3000)
lim_ll = gpd.GeoSeries([lim], crs=CRS).to_crs(4326).iloc[0]
ox.settings.use_cache = True
ox.settings.cache_folder = str(D / "osm_cache")


def matriz_rede(network_type, nome):
    gfile = D / f"rede_{nome}.graphml"
    if gfile.exists():
        G = ox.load_graphml(gfile)
    else:
        G = ox.graph_from_polygon(lim_ll, network_type=network_type, simplify=True, retain_all=False)
        ox.save_graphml(G, gfile)
    G = ox.project_graph(G, to_crs=f"EPSG:{CRS}")
    if network_type == "walk":
        G = G.to_undirected()
        comp = max(nx.connected_components(G), key=len)
    else:
        comp = max(nx.strongly_connected_components(G), key=len)
    G = G.subgraph(comp).copy()
    nodes = list(G.nodes)
    idx = {n: i for i, n in enumerate(nodes)}
    xy = np.array([[G.nodes[n]["x"], G.nodes[n]["y"]] for n in nodes])
    r, c, w = [], [], []
    for u, v, d in G.edges(data=True):
        r.append(idx[u]); c.append(idx[v]); w.append(d["length"])
    n = len(nodes)
    A = csr_matrix((w, (r, c)), shape=(n, n))
    if network_type == "walk":
        A = A.maximum(A.T)
    tree = cKDTree(xy)
    d_o, n_o = tree.query(orig)
    d_d, n_d = tree.query(dest)
    # carro: distância de cada setor até cada UBS (origem→destino): Dijkstra a partir das
    # UBS no grafo transposto dá exatamente isso
    Ad = A.T.tocsr() if network_type != "walk" else A
    dist_nodes = dijkstra(Ad, directed=(network_type != "walk"), indices=n_d)  # (n_ubs, n_nodes)
    M = dist_nodes[:, n_o].T + d_o[:, None] + d_d[None, :]
    print(f"[{nome}] nós={n:,} arestas={A.nnz:,} | acesso mediano origem→rede={np.median(d_o):.0f} m "
          f"(p95={np.percentile(d_o,95):.0f}) | UBS→rede mediano={np.median(d_d):.0f} m | inf={np.isinf(M).sum()}")
    pd.DataFrame({"cd_setor": setores.cd_setor, "snap_m": d_o}).to_csv(D / f"snap_{nome}.csv", index=False)
    return M


E = np.sqrt(((orig[:, None, :] - dest[None, :, :]) ** 2).sum(-1))
np.save(D / "dist_euclid.npy", E)
W = matriz_rede("walk", "pe")
np.save(D / "dist_pe.npy", W)
C = matriz_rede("drive", "carro")
np.save(D / "dist_carro.npy", C)

for nome, M in [("euclid", E), ("pe", W), ("carro", C)]:
    m = M.min(1)
    print(f"{nome:7s} dist. à UBS mais próxima: média={m.mean()/1000:.2f} km mediana={np.median(m)/1000:.2f} km max={m.max()/1000:.2f} km")
