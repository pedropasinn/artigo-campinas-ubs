// ============================================================================
// ARTIGO (versão 2, revisada) — Desertos de atenção primária em Campinas-SP
// Todos os números vêm de ../analise-v2/resultados/ (gerados por 01–07_*.py)
// ============================================================================

#set document(
  title: "A linha reta engana: distância pela rede, disponibilidade de equipes e desigualdade no acesso às UBS de Campinas-SP",
  author: "Pedro Henrique Gomes Pasin",
)

#set page(
  paper: "a4",
  margin: (x: 2.4cm, y: 2.5cm),
  numbering: "1",
  header: context {
    if counter(page).get().first() > 1 [
      #align(right)[#text(size: 8.5pt, fill: luma(110))[Acesso às UBS de Campinas-SP — distância pela rede e desigualdade]]
    ]
  },
)
#set text(font: "New Computer Modern", size: 11pt, lang: "pt", region: "br")
#set heading(numbering: "1.1")
#set par(justify: true, leading: 0.62em, first-line-indent: (amount: 1.4em, all: false), spacing: 0.9em)
#set math.equation(numbering: "(1)")
#show heading.where(level: 1): it => { v(1.0em); text(size: 13.5pt, weight: "bold")[#it]; v(0.5em) }
#show heading.where(level: 2): it => { v(0.7em); text(size: 11.5pt, weight: "bold")[#it]; v(0.3em) }
#show figure.caption: it => text(size: 9.5pt)[#it]
#show figure.where(kind: table): set figure.caption(position: top)
#set table(stroke: none, inset: (x: 6pt, y: 4pt))
#show table.cell.where(y: 0): set text(weight: "bold")
#set figure(gap: 0.8em, placement: auto)

#let fig = "figuras_v2/"
#let hline = table.hline(stroke: 0.6pt)
#let thin = table.hline(stroke: 0.3pt + luma(150))

// === TÍTULO ===
#align(center)[
  #text(size: 16pt, weight: "bold")[A linha reta engana: distância pela rede, disponibilidade de equipes e desigualdade no acesso às Unidades Básicas de Saúde de Campinas-SP]
  #v(0.8em)
  #text(size: 11pt)[*Pedro Henrique Gomes Pasin*#footnote[Trabalho desenvolvido na disciplina _Introdução à Estatística Espacial_ do Curso de Verão 2026 do IME-USP. Código e dados derivados: ver @sec:repro.]]
  // [coautoria: incluir aqui o(a) professor(a) responsável, se for o caso]
]
#v(0.6em)

#block(inset: (x: 0.8cm))[
  #set par(first-line-indent: 0pt)
  #text(size: 9.3pt)[
    *Resumo.* Avaliamos o acesso às Unidades Básicas de Saúde (UBS) dos 1.139.047 residentes de Campinas-SP com dados do Censo 2022 por setor censitário, endereços do CNEFE, equipes de Saúde da Família do CNES, redes do OpenStreetMap, beneficiários de planos de saúde (ANS) e internações do SIH/SUS. A distância a pé pela rede é, na mediana, 1,45 vez a distância em linha reta; com o limiar de 2 km, a população fora do alcance passa de 6,5% para 16,6%, e 114,6 mil pessoas seriam classificadas como atendidas pela linha reta. O desvio da rede não varia com a renda, mas a distância sim: as UBS ficam mais perto dos mais pobres, e 44,6% de quem está além de 2 km pertence ao quintil mais rico. Com 2,16 equipes por 10 mil habitantes, a disponibilidade (E2SFCA) é um problema à parte. Estimamos que 48% dos moradores dependem do SUS (74% no quintil mais pobre e 17% no mais rico); nesse cenário, os dois quintis mais pobres somam 38% dos SUS-dependentes distantes, e a vantagem dos mais pobres em equipes por usuário provavelmente desaparece. Cinco novas UBS escolhidas por um modelo de máxima cobertura aproximam cerca de 60 mil pessoas de uma unidade; as de baixa renda alcançadas passam de 953 para 10,4 mil quando a demanda é a população SUS-dependente. As internações por condições sensíveis à atenção primária, padronizadas por idade, não aumentam com a distância, mas o seu excesso sobre um desfecho de controle cai com a renda (razão entre o quintil mais rico e o mais pobre de 0,72; IC 95%: 0,61–0,85). Medir acesso pela rede e sobre a população SUS-dependente muda o diagnóstico; a distância, porém, não explica a desigualdade nas internações evitáveis.

    *Palavras-chave:* acessibilidade espacial; atenção primária à saúde; distância pela rede; E2SFCA; saúde suplementar; internações por condições sensíveis à atenção primária; problema de localização de máxima cobertura.
  ]
]

#v(0.4em)
#block(inset: (x: 0.8cm))[
  #set par(first-line-indent: 0pt)
  #text(size: 9.3pt)[
    *Abstract.* We assess access to primary care units (UBS) for the 1,139,047 residents of Campinas, Brazil, combining 2022 Census tract data, CNEFE address coordinates, Family Health teams (CNES), OpenStreetMap networks, private health plan enrolment (ANS) and public hospital admissions (SIH/SUS). Median walking distance along the network is 1.45 times the straight-line distance; with a 2 km threshold, the population out of reach rises from 6.5% to 16.6%, and 114.6 thousand people would be misclassified as served under straight-line distance. The network detour does not vary with income, but distance does: UBS are closer to the poor, and 44.6% of those beyond 2 km belong to the richest quintile. With 2.16 teams per 10,000 inhabitants, availability (E2SFCA) is a separate problem. We estimate that 48% of residents rely solely on the public system (74% in the poorest quintile, 17% in the richest); under this scenario the two poorest quintiles make up 38% of publicly dependent residents beyond 2 km, and the poor's advantage in teams per potential user probably disappears. Five new UBS chosen by a maximal covering model bring about 60 thousand people within 2 km; low-income residents reached rise from 953 to 10.4 thousand when demand is the publicly dependent population. Age-standardised admissions for ambulatory care sensitive conditions do not increase with distance, but their excess over a control outcome falls with income (richest-to-poorest quintile ratio 0.72; 95% CI 0.61–0.85). Measuring access along the network and for the publicly dependent population changes the diagnosis; distance, however, does not explain inequalities in avoidable hospitalisation.

    *Keywords:* spatial accessibility; primary health care; network distance; E2SFCA; private health insurance; ambulatory care sensitive conditions; maximal covering location problem.
  ]
]

#pagebreak()

= Introdução

A atenção primária é a porta de entrada preferencial do Sistema Único de Saúde (SUS) e responde pela maior parte das necessidades de cuidado da população ao longo da vida (Starfield, Shi & Macinko, 2005). Na Estratégia Saúde da Família (ESF), cada equipe é responsável por uma população adscrita a um território (Brasil, 2017), o que torna a proximidade física entre moradia e unidade um componente central do acesso, sobretudo para quem chega à UBS a pé. Entre as cinco dimensões do acesso propostas por Penchansky e Thomas (1981), duas são diretamente espaciais: a _acessibilidade_ (a relação entre a localização dos serviços e a dos usuários) e a _disponibilidade_ (o volume de oferta relativo à demanda).

Estudos de acessibilidade costumam medir a distância em linha reta (euclidiana), por ser simples e dispensar dados de infraestrutura. Mas ninguém caminha em linha reta: quarteirões, rodovias, ferrovias, rios, condomínios fechados e a própria forma da malha alongam o trajeto. Nos Estados Unidos, Boscoe, Henry e Zdeb (2012) estimaram que a rota de carro até o hospital mais próximo é, em média, 1,42 vez a distância em linha reta, com valores locais acima de 3 perto de barreiras físicas. Em Montreal, Apparicio et al. (2008) encontraram correlações acima de 0,95 entre distâncias euclidianas e pela rede, mas com erros relevantes concentrados nos subúrbios. Correlação alta não basta quando o objetivo é classificar pessoas como dentro ou fora de um limiar: um desvio sistemático de 40% a 50% desloca muita gente através da fronteira.

Este artigo quantifica esse efeito para a atenção primária em Campinas-SP, município de 1,14 milhão de habitantes com forte heterogeneidade socioespacial, e o articula com quatro questões: (i) se a distância e a disponibilidade de equipes se distribuem de forma desigual segundo a renda, para toda a população e para quem depende do SUS; (ii) como interpretar a dependência espacial dessas medidas; (iii) quanto se ganharia com novas UBS bem localizadas, e para quem; e (iv) se a distância à UBS se associa a internações evitáveis pela atenção primária. As contribuições são: (a) medir o desvio da rede de pedestres em escala de setor censitário, com origens definidas pelos endereços residenciais do Censo 2022, e mostrar quantas pessoas a linha reta classifica de forma errada; (b) separar _proximidade_ (distância à UBS mais próxima) de _disponibilidade_ (equipes por habitante, via E2SFCA), que geram mapas e conclusões diferentes; (c) estimar o gradiente de renda com dados contemporâneos (renda do Censo 2022) e índices de concentração com intervalos de confiança; (d) resolver o problema de localização de máxima cobertura (MCLP) para novas UBS, explicitando o conflito entre eficiência e equidade; (e) refazer essas medidas para a população sem plano médico, estimada por setor com dados da ANS e da Pesquisa Nacional de Saúde; e (f) confrontar a distância com as internações por condições sensíveis à atenção primária (ICSAP), usando o CEP de residência das internações do SIH/SUS e um desfecho de controle.

= Literatura relacionada

*Medidas de acessibilidade.* Razões simples entre oferta e população por unidade administrativa ignoram a distribuição interna da demanda e o atendimento além das fronteiras. Os modelos gravitacionais incorporam oferta, demanda e fricção da distância (Joseph & Bantock, 1982). O método _two-step floating catchment area_ (2SFCA) de Luo e Wang (2003) tornou-se referência: no primeiro passo, cada estabelecimento tem sua razão oferta/demanda calculada dentro de uma área de captação; no segundo, cada local soma as razões dos estabelecimentos alcançáveis. O _enhanced_ 2SFCA (E2SFCA) acrescenta um peso decrescente com a distância (Luo & Qi, 2009); variantes tratam de competição entre estabelecimentos (Wan, Zou & Sternberg, 2012), de sistemas mal dimensionados (Delamater, 2013) e da escolha do raio em áreas rurais (McGrail & Humphreys, 2009). Páez, Higgins e Vivona (2019) mostraram que a sobreposição de áreas de captação infla demanda e oferta de forma desigual no espaço, o que torna o índice espacialmente suavizado por construção, um ponto que retomamos na interpretação dos modelos espaciais.

*Tipos de distância.* Além de Boscoe et al. (2012) e Apparicio et al. (2008), Shahid et al. (2009) mostraram, para Calgary, que a distância euclidiana sempre subestima a distância pela rede e que os maiores erros aparecem em áreas periféricas, associadas a loteamentos recentes e à topografia.

*Brasil.* Medir acesso à saúde pela rede já é prática estabelecida no país. O projeto Acesso a Oportunidades (IPEA) estima tempos de viagem a pé, por transporte público e por carro até estabelecimentos de saúde nas 20 maiores cidades, incluindo Campinas, com roteamento sobre o OpenStreetMap (Pereira et al., 2021, 2022). Com essas estimativas, Tomasiello et al. (2024) mostraram que a população de baixa renda tende a ter _maior_ acessibilidade à atenção primária nas cidades estudadas, o que atribuem à maior capilaridade desses serviços. Pereira et al. (2021) aplicaram um índice FCA balanceado a leitos de UTI na pandemia, e Rocha et al. (2019) propuseram áreas de cobertura potencial de equipes de atenção primária a partir de setores censitários. Até onde sabemos, porém, os estudos brasileiros não reportam explicitamente o desvio rede/linha reta para a atenção primária, nem quantificam a reclassificação de pessoas entre "dentro" e "fora" de um limiar.

*Equidade.* A "lei dos cuidados inversos" (Tudor Hart, 1971) prevê que a disponibilidade de bons cuidados varia inversamente com a necessidade. No Brasil, a utilização de serviços é estratificada por renda (Neri & Soares, 2002; Travassos, Oliveira & Viacava, 2006), e a Política Nacional de Atenção Básica adota a equidade como princípio, o que orienta a implantação de equipes para áreas mais vulneráveis (Brasil, 2017). Na Região Metropolitana de Belo Horizonte, as unidades públicas de atenção primária concentram-se em áreas de grupos socio-ocupacionais inferiores, enquanto os serviços privados se concentram nas áreas de renda média e alta (Maas, Faria & Fernandes, 2019).

*Internações evitáveis.* As internações por condições sensíveis à atenção primária são hospitalizações que uma atenção primária oportuna e efetiva tenderia a evitar. A lista brasileira, com 19 grupos de diagnósticos, foi publicada na Portaria SAS/MS nº 221/2008 e construída por Alfradique et al. (2009), que a propõem como indicador de desempenho do sistema. Por medir um resultado e não a oferta, o indicador permite testar se as diferenças de acesso espacial têm consequência observável.

*Localização de serviços.* A escolha de novos locais é um problema clássico de otimização: o p-mediana minimiza a distância média ponderada (Hakimi, 1964; ReVelle & Swain, 1970), e o problema de localização de máxima cobertura (MCLP) maximiza a população a até uma distância-limite (Church & ReVelle, 1974). Wang (2012) discute a ligação entre medidas FCA e esses modelos.

= Dados e métodos

== Área de estudo

Campinas tem 795 km², 1.139.047 habitantes (Censo 2022) e 2.592 setores censitários, dos quais 2.523 têm moradores; 58 setores são rurais e reúnem 6.113 pessoas. A ocupação concentra-se no sul e no oeste do município; o norte e o leste combinam distritos (Barão Geraldo, Sousas, Joaquim Egídio), áreas urbanas de baixa densidade e áreas rurais (@fig:area).

#figure(image(fig + "fig1_area_estudo.png", width: 100%),
  caption: [Campinas-SP: densidade demográfica por setor censitário (Censo 2022), recortada à área com endereços residenciais, e UBS segundo o número de equipes de Saúde da Família ativas (CNES, dez./2025). No detalhe, o município na Região Metropolitana de Campinas.],
) <fig:area>

== Dados

*População e renda (IBGE, Censo 2022).* Usamos a malha de setores de 2022 e os agregados por setor: população residente (`V0001`, Básico) e rendimento nominal médio mensal dos responsáveis por domicílios particulares permanentes ocupados (`V06004`, Rendimento do Responsável). A renda está disponível para 2.502 setores com moradores (99,2% da população). Como os dados são contemporâneos à malha, não há interpolação entre censos.

*Origens (CNEFE 2022).* O centroide geométrico de um setor grande pode cair em área vazia. Definimos a origem de cada setor como a média das coordenadas dos endereços residenciais (domicílios particulares e coletivos) do Cadastro Nacional de Endereços para Fins Estatísticos, associados ao setor por localização. Isso foi possível em 2.558 setores; nos demais, usamos um ponto interior do polígono. A origem difere do centroide em 29 m na mediana e em 144 m no percentil 90.

*Oferta (CNES, dezembro/2025).* Selecionamos os estabelecimentos de Campinas dos tipos 01 (posto de saúde) e 02 (centro de saúde/unidade básica), ativos e com ao menos uma equipe de atenção primária ativa (eSF, tipo 70, ou eAP, tipo 76) na tabela de equipes do CNES. Restaram 69 UBS públicas com 246 equipes de Saúde da Família (2 a 6 por unidade; mediana 3); os três estabelecimentos excluídos são unidades prisionais. A capacidade de cada UBS é o seu número de equipes. As coordenadas são as do próprio CNES; todas caem dentro do município. Não incluímos UBS de municípios vizinhos, que podem atender moradores das bordas.

*Redes (OpenStreetMap).* Extraímos, com `osmnx`, a rede de pedestres (`network_type = "walk"`, inclui calçadas, passarelas e caminhos) e a rede viária para automóveis, em um polígono igual ao município mais 3 km, para não cortar rotas que passam por municípios vizinhos. Mantivemos o maior componente conexo: 61,6 mil nós na rede de pedestres e 42,4 mil na viária.

*Vulnerabilidade (IPEA).* O Índice de Vulnerabilidade Social (IVS) do Atlas da Vulnerabilidade Social, por Unidade de Desenvolvimento Humano (UDH), foi atribuído aos setores por média ponderada pela área de interseção. Como se refere a 2010, é usado apenas de forma descritiva.

== Distâncias

Para cada par setor–UBS calculamos: (i) a distância euclidiana entre a origem e a UBS; (ii) a distância pela rede de pedestres; e (iii) a distância pela rede viária, respeitando sentidos de circulação. As distâncias pela rede somam o trecho da origem até o nó mais próximo (mediana de 43 m; percentil 95 de 129 m), o caminho mínimo (algoritmo de Dijkstra) e o trecho final até a UBS. Todos os pares foram conectados, sem necessidade de imputação. O _desvio da rede_ de um setor é a razão entre a distância pela rede e a euclidiana até a UBS mais próxima, calculada para setores a mais de 200 m de uma UBS (abaixo disso, a razão é dominada pelos trechos de acesso). Usamos 2 km a pé, cerca de 25 minutos de caminhada, como limiar principal de "deserto" de atenção primária, e 1 km como limiar secundário. Não há norma brasileira que fixe esse raio; por isso apresentamos também a distribuição completa das distâncias e uma análise de sensibilidade.

== Índice E2SFCA

Com $S_j$ o número de equipes da UBS $j$, $P_k$ a população do setor $k$ e $d_(k j)$ a distância pela rede de pedestres,

$ R_j = S_j / (sum_(k : d_(k j) <= d_0) P_k thin w(d_(k j))), quad A_i = sum_(j : d_(i j) <= d_0) R_j thin w(d_(i j)), quad w(d) = exp[-beta (d / d_0)^2], $ <eq:e2sfca>

com $d_0 = 2$ km e $beta = 1$ no cenário base (@fig:decaimento, Apêndice). Expressamos $A_i$ em equipes por 10 mil habitantes. Por construção, $sum_i P_i A_i = sum_j S_j$ sempre que cada UBS tem moradores a até $d_0$: a média de $A_i$ ponderada pela população é a oferta municipal por habitante, e o índice só descreve como essa oferta se distribui. Por isso, a proporção da população abaixo de um parâmetro é limitada pela oferta total, e a comparamos com o parâmetro da Portaria GM/MS nº 3.493/2024, que vincula 3.000 pessoas a cada equipe de Saúde da Família em municípios com mais de 100 mil habitantes, ou seja, 3,33 equipes por 10 mil habitantes. A análise de sensibilidade varia $d_0 in {1; 1,5; 2; 2,5; 3; 4; 5}$ km e $beta in {0,5; 1; 1,5; 2}$.

== Desigualdade por renda

Formamos quintis e decis de renda ponderados pela população, de modo que cada quintil reúne cerca de 227 mil pessoas. Para cada grupo reportamos médias ponderadas da distância, da proporção da população além dos limiares e do E2SFCA. Como síntese usamos o índice de concentração $C = 2 thin "cov"_w (y, r) \/ macron(y)$, em que $r$ é a posição fracionária do setor na distribuição de renda: $C > 0$ indica concentração de $y$ entre os mais ricos. Como as variáveis são fortemente autocorrelacionadas, os intervalos de confiança vêm de um _bootstrap_ espacial em blocos (999 réplicas): os blocos são as áreas formadas pelos setores cuja UBS mais próxima a pé é a mesma (69 blocos).

== Autocorrelação espacial

A malha de 2022 tem pequenas folgas entre polígonos vizinhos; por isso definimos a vizinhança por contiguidade com tolerância de 2 m (contiguidade _fuzzy_). O único setor isolado foi ligado ao vizinho mais próximo, e a matriz $W$ foi padronizada por linha (média de 5,8 vizinhos); restam alguns pequenos componentes desconexos (na amostra da regressão, 2.484 setores no principal e 18 em quatro grupos menores, separados por grandes glebas). Testamos o I de Moran global com 999 permutações e classificamos os indicadores locais (LISA; Anselin, 1995) com 9.999 permutações e controle da taxa de falsas descobertas de 5% (Benjamini–Hochberg). No caso do E2SFCA, cuja suavidade é em parte mecânica (ver abaixo), o LISA é usado apenas para delimitar os agrupamentos, e não como teste de um processo espacial.

== Modelos de regressão

A pergunta substantiva é se setores de renda mais alta estão mais longe das UBS mesmo comparando setores com densidade, localização e situação urbana/rural semelhantes. Modelamos o logaritmo da distância a pé à UBS mais próxima em função do log da renda, do log da densidade, da distância ao centro (Largo do Rosário) e de um indicador de setor rural, para $n = 2.502$ setores. Estimamos um modelo por mínimos quadrados com erros-padrão robustos, os testes de multiplicadores de Lagrange (Anselin et al., 1996) e, por máxima verossimilhança, os modelos de erro espacial (SEM), de defasagem espacial (SAR) e de Durbin espacial (SDM; LeSage & Pace, 2009). Nos modelos com defasagem, reportamos os impactos direto, indireto e total da renda, com intervalos obtidos por simulação da distribuição assintótica dos parâmetros. Não usamos o E2SFCA como variável dependente: como o índice resulta de somas sobre áreas de captação que se sobrepõem, sua suavidade espacial é em grande parte mecânica (Páez, Higgins & Vivona, 2019), e um coeficiente autorregressivo alto não teria interpretação substantiva.

== Alocação de novas UBS

Formulamos o MCLP (Church & ReVelle, 1974): escolher $p$ locais, entre as origens dos setores a mais de 1 km a pé de uma UBS (1.469 candidatos), que maximizem a população hoje além de 2 km a pé que passaria a ficar a até 2 km. As distâncias candidato–setor foram calculadas na rede de pedestres, e o problema foi resolvido exatamente por programação inteira mista (HiGHS, via `scipy`) para $p = 1, dots, 10$. Comparamos o resultado com uma regra gulosa simples, que instala, a cada passo, uma unidade no setor mais populoso ainda descoberto, e com uma variante orientada à equidade, em que só conta a população dos dois quintis de renda mais baixos. Para recalcular o E2SFCA após a simulação, atribuímos 3 equipes (a mediana atual) a cada nova UBS.

== População dependente do SUS

O Censo não pergunta sobre planos de saúde. Estimamos, para cada setor, a proporção $p_s$ de moradores com plano médico por um modelo logístico na renda: $"logit"(p_s) = a + delta + b log y_s$, em que $y_s$ é a renda do responsável por morador do setor, em salários mínimos de 2022. A inclinação $b$ e o intercepto $a$ vêm do ajuste aos percentuais de pessoas com plano médico por faixa de renda domiciliar per capita na população urbana brasileira (Pesquisa Nacional de Saúde 2019, tabela SIDRA 7575; $hat(b) = 1,34$). O deslocamento $delta$ é calibrado para que a soma $sum_s P_s p_s$ reproduza os 589.513 vínculos a planos médico-hospitalares de residentes em Campinas registrados pela ANS em dezembro de 2025 (51,8% da população de 2022). A população SUS-dependente do setor é $P_s (1 - p_s)$. Com ela, recalculamos a proporção além de 2 km, os índices de concentração, o E2SFCA (com a população SUS-dependente como demanda) e o MCLP. A análise de sensibilidade multiplica a inclinação por 0,5 e 1,5, reduz o total da ANS em 15% (para descontar pessoas com mais de um plano) e remove o gradiente de renda. Além disso, propagamos a incerteza do modelo no _bootstrap_ em blocos: em cada réplica, os percentuais da PNS são sorteados a partir dos seus intervalos de confiança, a inclinação é reestimada, o total da ANS é sorteado entre 85% e 100% do registrado e o intercepto é recalibrado.

== Internações por condições sensíveis à atenção primária

Obtivemos do SIH/SUS as autorizações de internação hospitalar (AIH) do tipo normal de residentes em Campinas, com data de internação em 2023 ou 2024, e classificamos o diagnóstico principal segundo a lista da Portaria SAS/MS nº 221/2008. Como desfecho de controle usamos as demais internações clínicas, excluindo gravidez e parto, afecções perinatais e causas externas: se a distância à UBS afetasse as ICSAP por meio da atenção primária, a associação deveria ser mais forte nelas do que no controle. O CEP de residência foi distribuído entre setores na proporção dos endereços residenciais do CNEFE com aquele CEP. Para cada setor, o número esperado de internações é $E_s = (1 - p_s) sum_g P_(s g) r_g$, com $P_(s g)$ a população do setor na faixa etária $g$ (11 faixas do Censo 2022) e $r_g$ a taxa municipal por pessoa SUS-dependente da faixa. A razão de internação padronizada (RIP) é $O\/E$; seus intervalos de confiança são exatos de Poisson. A comparação principal é a razão entre a RIP das ICSAP e a do controle, que cancela erros comuns de denominador (por exemplo, na estimativa de $p_s$); seus intervalos vêm do _bootstrap_ em blocos com incerteza do modelo de cobertura. Para 193 setores com dados etários sob sigilo, usamos a estrutura etária municipal. Estimamos também modelos binomiais negativos com _offset_ $log E_s$, com o log da distância a pé, o E2SFCA da população SUS-dependente e o log da renda como covariáveis e erros-padrão agrupados pela UBS mais próxima.

== Reprodutibilidade <sec:repro>

Todo o processamento foi feito em Python 3.13 (`geopandas`, `osmnx`, `scipy`, `libpysal`, `esda`, `spreg`, `statsmodels`). Sete scripts reproduzem integralmente dados derivados, tabelas e figuras a partir das fontes públicas citadas: preparação dos dados, distâncias, análises principais, figuras, extensões (SUS-dependência e ICSAP), suas figuras e as análises de robustez dos intervalos.

= Resultados

== Panorama

A @tab:descritivas resume os dados. As 246 equipes correspondem a 2,16 equipes por 10 mil habitantes, ou uma equipe para cada 4.630 pessoas. Pelo parâmetro federal de 3.000 pessoas por equipe, a capacidade nominal cobre 738 mil pessoas (64,8% da população), sem considerar a parcela coberta por planos privados de saúde, tratada na @sec:sus.

#figure(
  table(
    columns: (auto, auto),
    align: (left, right),
    hline,
    [Indicador], [Valor],
    thin,
    [População residente (Censo 2022)], [1.139.047],
    [Setores censitários (com moradores)], [2.592 (2.523)],
    [UBS com equipe de Saúde da Família ativa], [69],
    [Equipes de Saúde da Família (eSF)], [246],
    [Equipes por 10 mil habitantes], [2,16],
    [Rendimento médio do responsável (média ponderada, R\$ de 2022)], [4.462],
    [Rendimento médio do responsável: decis 1 e 9 entre setores (R\$)], [1.759 e 9.741],
    [IVS médio (2010, ponderado)], [0,217],
    hline,
  ),
  caption: [Características da área de estudo],
) <tab:descritivas>

== Linha reta versus rede

A distância pela rede é sempre maior, e a diferença não é pequena (@tab:distancias; @fig:euclid). Na mediana ponderada pela população, o desvio da rede de pedestres é de 1,45 (percentis 10 e 90: 1,23 e 1,96); na rede viária, de 1,55. A metade da população mora a até 1,11 km a pé da UBS mais próxima, contra 0,74 km em linha reta.

#figure(
  table(
    columns: (auto, auto, auto, auto),
    align: (left, right, right, right),
    hline,
    [], [Linha reta], [Rede a pé], [Rede viária],
    thin,
    [Distância média (km)#super[a]], [0,97], [1,47], [1,60],
    [Distância mediana (km)#super[a]], [0,74], [1,11], [1,25],
    [Percentil 90 (km)#super[a]], [1,68], [2,40], [2,75],
    thin,
    [População além de 1 km], [375.938], [645.993], [714.708],
    [#h(1em)% da população], [33,0%], [56,7%], [62,7%],
    [População além de 2 km], [73.947], [188.562], [243.389],
    [#h(1em)% da população], [6,5%], [16,6%], [21,4%],
    [#h(1em)setores], [191], [450], [595],
    hline,
  ),
  caption: [Distância à UBS mais próxima segundo a métrica. #super[a]Estatísticas ponderadas pela população.],
) <tab:distancias>

#figure(image(fig + "fig2_euclid_vs_rede.png", width: 100%),
  caption: [(a) Distância em linha reta e pela rede de pedestres até a UBS mais próxima, por setor (área do ponto proporcional à população); as retas indicam razões de 1, 1,45 (mediana) e 2. (b) Proporção acumulada da população segundo a distância à UBS mais próxima, para as três métricas.],
) <fig:euclid>

O efeito sobre a identificação de desertos é grande. Com o limiar de 2 km, a população além do alcance passa de 73,9 mil (linha reta) para 188,6 mil (rede a pé), 2,5 vezes mais. São 114.615 pessoas (10,1% da população, em 259 setores) que estão a menos de 2 km da UBS em linha reta e a mais de 2 km pela rede. Com o limiar de 1 km, a reclassificação atinge 270 mil pessoas (23,7%). A @fig:mapas-dist mostra onde isso acontece: além das áreas rurais e dos distritos do norte e do leste, que estão longe por qualquer métrica, há faixas extensas nas bordas da mancha urbana e entre bairros separados por barreiras, onde só a rede revela a distância real.

#figure(image(fig + "fig3_mapas_distancia.png", width: 100%),
  caption: [(a) Distância a pé, pela rede, até a UBS mais próxima. (b) Setores reclassificados: em laranja, os que estão a menos de 2 km em linha reta mas a mais de 2 km pela rede. Cada setor é desenhado apenas na área com endereços residenciais (CNEFE 2022); os pontos são as UBS.],
) <fig:mapas-dist>

O desvio da rede não depende da renda: a correlação de Spearman entre renda do setor e desvio é −0,03, e o desvio médio varia apenas entre 1,51 e 1,56 de um quintil para outro (@tab:quintis). Ou seja, em Campinas o viés da linha reta é aproximadamente proporcional e atinge ricos e pobres na mesma medida; o que muda entre os grupos é a distância em si.

== Disponibilidade de equipes (E2SFCA)

O E2SFCA combina distância e capacidade e produz um mapa diferente do da distância (@fig:e2sfca a). Como 16,6% da população está a mais de 2 km de qualquer UBS, esses setores têm índice zero. Entre os demais, a disponibilidade é baixa em quase todo o centro expandido: as UBS estão próximas, mas atendem muitas pessoas, e o número de equipes por habitante fica abaixo do parâmetro. Valores altos aparecem em torno de UBS com muitas equipes relativamente à população do entorno, sobretudo nos distritos e em parte do sudoeste. Ao todo, 80,0% da população vive em setores abaixo de 3,33 equipes por 10 mil habitantes, e 23,2% abaixo da metade desse valor (excluindo os índices zero). O Gini do índice, ponderado pela população, é 0,40 com a rede de pedestres e 0,30 com a linha reta; excluindo os zeros, que refletem falta de proximidade e não de capacidade, é 0,28 e 0,25. Como a média do índice é a oferta municipal (2,16), a proporção abaixo do parâmetro é em grande parte consequência da oferta total; a informação do mapa está na distribuição.

Esse resultado separa dois problemas de natureza diferente: a _falta de proximidade_, típica das bordas e das áreas de baixa densidade, que só se resolve com novas unidades; e a _falta de capacidade_, típica das áreas densas atendidas por poucas equipes, que se resolve ampliando equipes nas unidades existentes.

#figure(image(fig + "fig4_e2sfca_lisa.png", width: 100%),
  caption: [(a) Índice E2SFCA (rede a pé; $d_0 = 2$ km; $beta = 1$), em equipes de Saúde da Família por 10 mil habitantes; a escala está centrada no parâmetro da Portaria GM/MS nº 3.493/2024 (3,33). (b) Agrupamentos locais (LISA) do E2SFCA, com controle da taxa de falsas descobertas de 5%.],
) <fig:e2sfca>

== Gradiente de renda

A proximidade às UBS favorece os mais pobres (@tab:quintis; @fig:renda). A distância média a pé é de 1,17 km no primeiro quintil e de 2,29 km no quinto. A população além de 2 km é de 7,6% no primeiro quintil e de 36,9% no quinto, e o índice de concentração da distância a pé é positivo (0,159; IC 95%: 0,083–0,221), indicando distâncias maiores entre os mais ricos. O mesmo vale para o E2SFCA, concentrado entre os mais pobres (índice de concentração de −0,109; IC 95%: −0,163 a −0,042). Os intervalos, do _bootstrap_ espacial em blocos, são cerca de duas vezes mais largos que os de uma reamostragem independente de setores. Dos 188,6 mil moradores além de 2 km, 84,1 mil (44,6%) estão no quintil mais rico, e 38,9 mil nos dois quintis mais pobres.

#figure(
  text(size: 9.5pt, table(
    columns: (1.5fr, 1fr, 1fr, 1fr, 1fr, 0.9fr, 0.8fr),
    align: (left, right, right, right, right, right, right),
    hline,
    [Quintil], [Renda (R\$)], [Dist. reta (km)], [Dist. a pé (km)], [> 2 km a pé], [E2SFCA], [Desvio],
    thin,
    [1 (mais pobre)], [1.725], [0,76], [1,17], [7,6%], [2,33], [1,54],
    [2], [2.362], [0,72], [1,11], [9,5%], [2,67], [1,56],
    [3], [3.182], [0,81], [1,23], [9,6%], [2,50], [1,53],
    [4], [4.671], [1,05], [1,55], [19,1%], [2,04], [1,51],
    [5 (mais rico)], [10.366], [1,47], [2,29], [36,9%], [1,26], [1,56],
    hline,
  )),
  caption: [Acesso às UBS por quintil de renda do responsável (Censo 2022). Cada quintil reúne cerca de 227 mil pessoas; médias ponderadas pela população. E2SFCA em equipes por 10 mil habitantes; desvio = razão rede a pé/linha reta.],
) <tab:quintis>

#figure(image(fig + "fig5_gradiente_renda.png", width: 100%),
  caption: [Acesso segundo o decil de renda do setor: (a) distância média até a UBS mais próxima; (b) população a pé além de 1 km e de 2 km; (c) E2SFCA. Faixas: intervalos de confiança de 95% (_bootstrap_ espacial em blocos).],
) <fig:renda>

O gradiente não é linear: até o sexto decil a distância é quase constante, e ela cresce nos quatro decis superiores, sobretudo no último (@fig:renda). Esse padrão é compatível com uma rede de UBS implantada prioritariamente nos bairros populares e com a presença de população de alta renda em áreas periféricas de baixa densidade (@fig:area).

== Autocorrelação espacial

Todas as variáveis apresentam autocorrelação espacial positiva e significativa (@tab:moran). A da distância é muito alta (I = 0,89), como é de esperar para uma distância à unidade mais próxima, que varia continuamente no espaço. O desvio da rede tem autocorrelação moderada (I = 0,31): os trechos de rede tortuosa formam manchas, mas há bastante variação local.

#figure(
  table(
    columns: (auto, auto, auto),
    align: (left, right, right),
    hline,
    [Variável], [I de Moran], [z],
    thin,
    [Distância a pé à UBS mais próxima], [0,890], [71,0],
    [Rendimento médio do responsável (2022)], [0,687], [58,2],
    [IVS (2010)], [0,843], [68,0],
    [E2SFCA (rede a pé)], [0,607], [48,2],
    [Desvio da rede (rede a pé/linha reta)], [0,307], [26,4],
    hline,
  ),
  caption: [I de Moran global (2.523 setores com moradores). Em todos os casos, pseudo-p = 0,001 (999 permutações).],
) <tab:moran>

O LISA do E2SFCA (@fig:e2sfca b) identifica 317 setores no agrupamento Baixo-Baixo, com 134,8 mil moradores, e apenas 16 no Alto-Alto (4,9 mil moradores); há 6 _outliers_ espaciais. A renda média dos responsáveis no agrupamento Baixo-Baixo (R\$ 7.565) é 70% maior que a média municipal (R\$ 4.462), e 76,6% dos seus moradores estão nos dois quintis de renda mais altos: os agrupamentos de baixa disponibilidade são majoritariamente de renda média e alta, embora incluam também áreas centrais densas.

== Modelos de regressão

No modelo de mínimos quadrados, um aumento de 10% na renda do setor está associado a uma distância 4,5% maior até a UBS ($hat(beta) = 0,459$; @tab:regressao), controlando densidade, distância ao centro e situação rural ($R^2 = 0,24$). Os resíduos, porém, têm forte autocorrelação (I = 0,68), e os testes de multiplicadores de Lagrange rejeitam a ausência de dependência espacial tanto no erro quanto na defasagem, mesmo em suas versões robustas (LM-erro robusto = 71,5; LM-defasagem robusto = 276,6; p < 0,001).

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (left, right, right, right, right),
    hline,
    [], [MQO], [SEM], [SAR], [SDM],
    thin,
    [log(renda)], [0,459\*\*\*], [0,066\*\*\*], [0,054\*\*\*], [0,052\*\*],
    [], [(0,024)], [(0,018)], [(0,011)], [(0,018)],
    [log(densidade)], [−0,117\*\*\*], [−0,008], [−0,020\*\*\*], [−0,016\*\*],
    [], [(0,011)], [(0,005)], [(0,005)], [(0,005)],
    [Dist. ao centro (km)], [0,033\*\*\*], [0,039\*\*], [0,000], [0,054\*\*],
    [], [(0,004)], [(0,014)], [(0,002)], [(0,020)],
    [Rural], [0,444\*\*\*], [0,407\*\*\*], [0,346\*\*\*], [0,412\*\*\*],
    [], [(0,107)], [(0,047)], [(0,053)], [(0,055)],
    [$lambda$ / $rho$], [—], [0,936\*\*\*], [0,903\*\*\*], [0,909\*\*\*],
    thin,
    [AIC], [4.736,2], [1.414,4], [1.398,4], [1.353,1],
    [I de Moran dos resíduos], [0,681], [−0,020], [−0,002], [−0,010],
    hline,
  ),
  caption: [Determinantes do log da distância a pé à UBS mais próxima ($n = 2.502$ setores). Erros-padrão entre parênteses (robustos no MQO). O SDM inclui as defasagens espaciais das covariáveis (não mostradas; ver material suplementar). \*\* p < 0,01; \*\*\* p < 0,001.],
) <tab:regressao>

Os modelos espaciais eliminam a autocorrelação residual, e o SDM tem o menor AIC; a razão de verossimilhança rejeita a restrição do SEM ($chi^2_4 = 71,3$; p < 0,001). O coeficiente da renda cai de 0,46 para cerca de 0,05 nos modelos espaciais, mas isso não significa que a associação desapareça. No SDM, o impacto direto da renda é pequeno (0,074; IC 95%: 0,039–0,104), enquanto o impacto total, que inclui a propagação pela vizinhança, é de 0,56 (0,28–0,84), da mesma ordem do MQO. Comparando um setor com seus vizinhos imediatos, a renda pesa pouco; o que se associa à distância é a renda do bairro como um todo. O gradiente da @tab:quintis é, portanto, sobretudo _regional_: bairros inteiros de renda alta estão longe das UBS, e não setores ricos isolados em meio a bairros bem servidos. Os coeficientes autorregressivos próximos de 1 ($rho approx 0,9$; $lambda approx 0,94$) refletem a continuidade espacial da distância à unidade mais próxima, e não um mecanismo de transbordamento, e ficam perto do limite de estacionariedade; por isso lemos os impactos como descrição da escala do gradiente, e não como efeitos causais de políticas.

== Sensibilidade

A população fora do alcance de qualquer UBS depende fortemente do raio adotado: com a rede de pedestres, é de 56,7% com 1 km, 30,9% com 1,5 km, 16,6% com 2 km e 7,0% com 3 km (@fig:sensibilidade a). Em todos os raios, a linha reta indica bem menos gente: entre 39% (com 2 km) e 58% (com 1 km) do valor obtido pela rede. Já a ordenação dos setores pelo E2SFCA é robusta ao parâmetro de decaimento: com $d_0 = 2$ km, a correlação de Spearman com o cenário base fica entre 0,97 e 0,99 para $beta$ entre 0,5 e 2. O raio importa mais: a correlação cai para cerca de 0,6 com 1 km ou 4 km (@fig:sensibilidade b). Qualquer que seja o cenário, a proporção da população abaixo do parâmetro federal fica entre 69% e 93%, porque a oferta total (2,16 equipes por 10 mil habitantes) é inferior a ele.

#figure(image(fig + "fig6_sensibilidade.png", width: 100%),
  caption: [(a) População sem UBS dentro do raio de captação, por métrica. (b) Correlação de Spearman entre o E2SFCA de cada combinação de raio $d_0$ e decaimento $beta$ e o cenário base ($d_0 = 2$ km, $beta = 1$), com a rede de pedestres.],
) <fig:sensibilidade>

== Novas UBS: eficiência e equidade

O MCLP indica que 5 novas UBS bem localizadas trariam 62,2 mil pessoas para menos de 2 km a pé, um terço da população hoje descoberta, reduzindo-a de 16,6% para 11,1% dos moradores (@fig:alocacao). A regra gulosa (instalar no setor descoberto mais populoso) alcança apenas 12,1 mil pessoas com as mesmas 5 unidades, cinco vezes menos, porque setores populosos isolados nem sempre ficam no centro de manchas extensas de população descoberta. Com 10 novas UBS, o ganho chega a 98 mil pessoas (52% da população descoberta), com retornos decrescentes a partir da oitava unidade.

#figure(image(fig + "fig7_alocacao.png", width: 100%),
  caption: [(a) Simulação de 5 novas UBS pelo modelo de máxima cobertura (estrelas) e pela variante com foco nos dois quintis de renda mais baixos (losangos); as cores indicam a situação de cada área após a solução de máxima cobertura. (b) População que passa a ficar a até 2 km a pé, segundo o número de novas UBS, no ótimo do MCLP e com a regra gulosa por população.],
) <fig:alocacao>

A solução eficiente, porém, escolhe bairros de renda média e alta no norte e no centro-leste: das 62,2 mil pessoas beneficiadas, apenas 953 moram em setores dos dois quintis de renda mais baixos. A variante orientada à equidade escolhe cinco locais nas bordas sudoeste e oeste e alcança 17,8 mil das 38,9 mil pessoas de baixa renda hoje a mais de 2 km (46%), com ganho total de 21 mil pessoas. A escolha entre as duas não é técnica: ela depende de quem se pretende alcançar, e também de quanto da população de alta renda descoberta de fato usa o SUS, o que examinamos a seguir.

== Quem depende do SUS <sec:sus>

O modelo calibrado estima 549,5 mil moradores sem plano médico (48,2%), com forte gradiente de renda: 73,6% no primeiro quintil, 62,7% no segundo, 51,1% no terceiro, 36,4% no quarto e 17,4% no quinto (@fig:sus a). A @tab:sus refaz as principais medidas para essa população.

#figure(
  table(
    columns: (auto, auto, auto),
    align: (left, right, right),
    hline,
    [], [População total], [Pop. SUS-dependente],
    thin,
    [Pessoas], [1.139.047], [549.534],
    [Além de 2 km em linha reta], [73.947 (6,5%)], [24.063 (4,4%)],
    [Além de 2 km a pé], [188.562 (16,6%)], [68.423 (12,5%)],
    [#h(1em)reclassificados pela rede], [114.615], [44.360],
    [Dos que estão além de 2 km a pé:], [], [],
    [#h(1em)% nos quintis 1–2], [20,6%], [38,5% (25,1; 52,4)],
    [#h(1em)% no quintil 5], [44,6%], [21,3%],
    [E2SFCA médio (equipes/10 mil)], [2,16], [4,48],
    [Abaixo de 3,33 equipes/10 mil], [80,0%], [35,1%],
    [Índice de concentração: distância a pé], [0,159 (0,083; 0,221)], [0,097 (0,044; 0,154)],
    [Índice de concentração: E2SFCA], [−0,109 (−0,163; −0,042)], [0,057 (−0,004; 0,096)],
    hline,
  ),
  caption: [Acesso às UBS para toda a população e para a população estimada sem plano médico. No E2SFCA da segunda coluna, a demanda é a população SUS-dependente. IC 95% por _bootstrap_ espacial em blocos; na segunda coluna, incluem a incerteza do modelo de cobertura. Valores positivos do índice de concentração indicam concentração entre os mais ricos.],
) <tab:sus>

Três resultados mudam. Primeiro, a distância continua desfavorável aos mais ricos, mas o índice de concentração cai cerca de 40%, e a composição de quem está longe se inverte: entre os SUS-dependentes a mais de 2 km a pé, 38,5% estão nos dois quintis mais pobres e 21,3% no mais rico (@fig:sus b). Segundo, a disponibilidade por pessoa que depende do SUS é maior (4,48 equipes por 10 mil, em média), e a capacidade nominal de 738 mil pessoas supera a população SUS-dependente. A comparação com o parâmetro federal, porém, mistura bases, porque a Estratégia Saúde da Família é territorial e universal: o parâmetro se refere a toda a população adscrita, e não só a quem não tem plano. Terceiro, o E2SFCA provavelmente deixa de favorecer os mais pobres: por pessoa SUS-dependente, o primeiro quintil tem a menor disponibilidade (3,82 equipes por 10 mil; IC 95%: 3,06–4,26; nos demais quintis, de 4,36 a 5,22), e o índice de concentração passa a ser positivo (0,057), embora o intervalo, que incorpora a incerteza do modelo de cobertura, toque o zero (−0,004 a 0,096; 96% das réplicas positivas). Como os pobres dependem mais do SUS, a proximidade das UBS não se traduz em mais equipes por usuário potencial.

Esse último resultado depende da inclinação do gradiente de cobertura, que tomamos da PNS para o Brasil urbano. Com metade da inclinação, o índice de concentração do E2SFCA fica próximo de zero (−0,015); com 1,5 vez, sobe para 0,105; sem gradiente, volta ao valor da população total (−0,109). Reduzir em 15% o total da ANS altera pouco as conclusões (0,037). Esses resultados devem ser lidos como um cenário, condicionado a um modelo de cobertura ecológico, e não como estimativa direta: a direção da mudança é estável; a sua magnitude, não.

#figure(image(fig + "fig8_sus_dependencia.png", width: 100%),
  caption: [(a) Proporção estimada de moradores sem plano médico, por setor (modelo calibrado pela ANS, dez./2025, com gradiente de renda da PNS 2019). (b) Distribuição, por quintil de renda, das pessoas a mais de 2 km a pé da UBS mais próxima: toda a população e apenas a SUS-dependente.],
) <fig:sus>

Com a população SUS-dependente como demanda, o MCLP com 5 novas UBS escolhe dois locais diferentes e alcança 22,2 mil pessoas SUS-dependentes, contra 16,8 mil na solução calculada com a população total; entre os moradores beneficiados, 10,4 mil vivem em setores dos dois quintis mais pobres, contra 953. O custo de eficiência é pequeno: a solução SUS alcança 58,7 mil moradores no total, contra 62,2 mil. Ponderar a demanda por quem depende do SUS reduz, sem eliminar, o conflito entre eficiência e equidade da seção anterior.

== Distância e internações evitáveis

Em 2023 e 2024 houve 113.926 internações de residentes em Campinas no SIH/SUS, das quais 17.664 (15,5%) por condições sensíveis à atenção primária e 62.029 pelas demais causas clínicas do controle. Considerando as ICSAP com CEP localizado, a taxa é de 153 por 10 mil pessoas SUS-dependentes por ano. Os grupos mais frequentes foram doenças pulmonares, doenças cerebrovasculares, infecções urinárias e insuficiência cardíaca. O CEP de residência foi localizado em 95,2% das ICSAP.

#figure(image(fig + "fig9_icsap.png", width: 100%),
  caption: [Razão de internação padronizada por idade (observado/esperado), com denominador SUS-dependente, para ICSAP e para as demais internações clínicas (controle), segundo (a) a distância a pé à UBS mais próxima e (b) o quintil de renda do setor. SIH/SUS, residentes em Campinas, 2023–2024. Barras: IC 95% exatos de Poisson.],
) <fig:icsap>

As ICSAP não aumentam com a distância; ao contrário, diminuem levemente (@fig:icsap a). A razão padronizada é de 1,08 (IC 95%: 1,04–1,12) até 500 m e de 0,91 (0,87–0,95) além de 2 km, e o controle tem praticamente o mesmo perfil (1,05 e 0,96): a razão ICSAP/controle além de 2 km, relativa à de até 500 m, é de 0,93 (0,85–1,02). No modelo binomial negativo, cada duplicação da distância está associada a uma taxa de ICSAP 7% menor (razão de taxas de 0,899 por unidade de log; IC 95%: 0,818–0,988), muito próxima da observada para o controle (0,917; 0,865–0,973). O E2SFCA não tem associação com nenhum dos dois desfechos (0,968; 0,892–1,050 para as ICSAP), e a renda do setor, nesse modelo, tem associação negativa com as ICSAP, mas imprecisa (0,857; 0,703–1,045). Os resíduos mantêm autocorrelação pequena (I de Moran = 0,05; p = 0,002). O padrão por renda é outro (@fig:icsap b): a razão padronizada das ICSAP cai de 1,05 no primeiro quintil para 0,75 no quinto, enquanto a do controle varia entre 0,90 e 1,07 sem tendência clara. A razão entre os dois desfechos, que cancela erros comuns de denominador, é de 1,15 (1,10–1,21) no primeiro quintil e de 0,83 (0,70–0,98) no quinto; a razão entre os dois quintis é de 0,72 (0,61–0,85). O excesso de internações evitáveis em relação ao controle acompanha a renda, e não a distância.

= Discussão

*O viés da linha reta.* O trajeto a pé até a UBS é cerca de 45% mais longo que a linha reta (a distância euclidiana o subestima em cerca de 31%) e, com isso, deixou de contar como "distante" uma em cada dez pessoas do município. O desvio que encontramos (mediana de 1,45 a pé e 1,55 de carro) é próximo do índice de 1,42 estimado por Boscoe et al. (2012) para rotas de carro nos EUA, mas o que importa para o planejamento é o efeito sobre os limiares: como a maior parte da população vive entre 0,5 e 2 km da UBS mais próxima, um desvio de 45% desloca muita gente através de qualquer fronteira escolhida. Fatores de correção constantes (multiplicar a linha reta por 1,4) recuperariam bem a média, mas não a variação local: entre os percentis 10 e 90, o desvio vai de 1,23 a 1,96. Quando a rede está disponível, como no OpenStreetMap, não há razão para não usá-la.

Shahid et al. (2009) encontraram os maiores erros em áreas periféricas; em Campinas, onde parte da periferia é pobre e parte é rica, o desvio da rede é indiferente à renda. O que pesa contra as periferias é a distância, não o erro da sua medida.

*Proximidade não é disponibilidade.* A cidade tem dois problemas de acesso com geografias diferentes. A falta de proximidade concentra-se nas bordas da mancha urbana, nos distritos e em loteamentos de alta renda; a falta de capacidade concentra-se nas áreas densas, onde a UBS está perto mas as equipes são poucas para tanta gente. O segundo problema é, em parte, estrutural: as 246 equipes cobririam 65% da população pelo parâmetro federal. Como quase metade dos moradores tem plano médico, a capacidade nominal chega a superar a população SUS-dependente; o problema passa a ser a distribuição dessa capacidade entre quem dela precisa.

*Cuidados inversos?* No que se refere à proximidade, não. As UBS estão mais perto dos mais pobres, em linha com o princípio de equidade da Política Nacional de Atenção Básica (Brasil, 2017) e com as evidências do projeto Acesso a Oportunidades para as grandes cidades brasileiras (Tomasiello et al., 2024). Os desertos de proximidade são, em sua maioria, de renda média e alta, e nossas estimativas confirmam que essa população tem, em grande parte, plano médico. Quando a análise se restringe a quem depende do SUS, porém, o quadro fica menos favorável: os dois quintis mais pobres passam a responder por quase 40% dos SUS-dependentes distantes, e a disponibilidade de equipes por usuário potencial é menor no quintil mais pobre. A proximidade das UBS aos bairros populares, que é real, não basta para compensar a maior dependência desses bairros em relação ao SUS. Medir acesso sobre o total de residentes, como é habitual, tende a superestimar a equidade da rede.

*Interpretação dos modelos espaciais.* Coeficientes autorregressivos elevados em modelos estimados sobre índices FCA ou distâncias podem ser lidos, equivocadamente, como evidência de "transbordamentos" ou de efeitos multiplicadores de intervenções. Essa leitura não se sustenta: o índice é uma média móvel espacial da oferta, e a distância à unidade mais próxima é contínua no espaço; em ambos os casos, a dependência é gerada pela própria construção da variável. Os modelos espaciais servem aqui para obter inferência correta sobre as covariáveis, e sua principal mensagem, pela decomposição dos impactos, é que o gradiente de renda opera na escala de bairros e regiões.

*Distância e desfechos.* A ausência de associação positiva entre distância e ICSAP, e a semelhança com o desfecho de controle, não sustentam a hipótese de que, dentro de Campinas, as diferenças de distância à UBS se traduzam em mais internações evitáveis. Esse resultado nulo deve ser lido com cautela: a localização pelo CEP introduz erro de exposição, já que metade dos CEPs cai em mais de um setor, e esse erro tende a atenuar associações. A leve redução das internações nos setores mais distantes, comum às ICSAP e ao controle, é compatível com confundimento residual, como uma cobertura por planos maior do que a estimada nas periferias de alta renda, ou com o uso de hospitais conforme a proximidade, e não deve ser lida como efeito protetor da distância. O gradiente de renda específico das ICSAP é coerente com o uso do indicador como marcador de desempenho da atenção primária (Alfradique et al., 2009), mas o desenho é ecológico e transversal: ele mostra onde as internações evitáveis se concentram, não por quê. Na prática, a distância é uma condição necessária, mas não suficiente, do acesso; a qualidade e a resolutividade do cuidado, que não medimos, provavelmente importam mais na escala intraurbana.

*Implicações para o planejamento.* Quatro recomendações decorrem dos resultados: (i) diagnósticos de cobertura territorial devem usar distâncias pela rede de pedestres; (ii) a expansão deve distinguir áreas que precisam de novas unidades, onde falta proximidade, de áreas que precisam de mais equipes, onde falta capacidade; (iii) a demanda deve ser a população que depende do SUS, e não o total de residentes, nas medidas de acesso e nos modelos de localização; e (iv) os modelos de localização devem ser rodados com mais de uma função-objetivo, porque a solução de máxima cobertura e a solução orientada à equidade apontam para regiões diferentes da cidade.

== Limitações

Primeiro, a rede de pedestres do OpenStreetMap pode omitir atalhos informais ou incluir passagens de uso restrito, como portarias de condomínio; a distância a pé também ignora a declividade, a segurança e as travessias de vias expressas. Segundo, cada setor é representado por um único ponto de origem; embora ele siga os endereços residenciais, a distância varia dentro de setores grandes. Terceiro, a capacidade é medida pelo número de equipes, sem considerar a carga horária dos profissionais, a composição das equipes ou a oferta de atendimento à demanda espontânea. Quarto, a população SUS-dependente é uma estimativa de modelo: a inclinação vem da PNS para o Brasil urbano, e não para Campinas; a renda do responsável por morador é uma aproximação da renda domiciliar per capita; a ANS conta vínculos, e não pessoas, segundo o município informado no contrato; e supusemos cobertura igual entre faixas etárias dentro de cada setor. Por isso apresentamos a sensibilidade desses resultados. Quinto, a análise das ICSAP é ecológica e transversal: atribui o CEP de residência aos setores proporcionalmente aos endereços (metade dos CEPs cai em mais de um setor), conta internações e não pessoas, não inclui internações na rede privada nem as de residentes internados fora do Estado de São Paulo, e não controla a morbidade de base além da idade. Sexto, não usamos os territórios oficiais das equipes, que a Prefeitura de Campinas não publica em formato aberto, nem tempos de viagem por transporte público, por falta de um GTFS oficial e atualizado do sistema municipal; o único feed disponível é uma extração não oficial de 2020. O IVS refere-se a 2010 e foi usado apenas de forma descritiva. Por fim, os resultados dependem do limiar de distância e do raio de captação: a subestimação pela linha reta e o gradiente de renda da distância se mantêm em toda a faixa testada, mas a ordenação dos setores pelo E2SFCA muda bastante com raios de 1 km ou de 4 km ou mais (@fig:sensibilidade). Embora tenhamos calculado distâncias de carro, a análise privilegia a caminhada, o modo de acesso mais relevante para a atenção primária. Extensões naturais incluem a comparação com os territórios e cadastros das equipes, a análise de utilização (SISAB) e a replicação para cidades com morfologias urbanas diferentes.

= Conclusão

Em Campinas, o trajeto a pé até a UBS mais próxima é cerca de 45% mais longo que a linha reta, que deixa de identificar 114,6 mil pessoas que estão a mais de 2 km de caminhada de uma unidade. A rede de UBS favorece os mais pobres em proximidade, e os desertos de distância são majoritariamente de renda média e alta, em boa parte cobertos por planos de saúde. Restrita a quem depende do SUS, num cenário estimado com dados da ANS e da PNS, a análise indica que os mais pobres respondem por quase 40% dos distantes e provavelmente têm a menor disponibilidade de equipes por usuário potencial. A dependência espacial dessas medidas é forte e em grande parte mecânica, e não deve ser lida como transbordamento causal. Cinco novas UBS poderiam aproximar cerca de 60 mil pessoas de uma unidade, e o número de pessoas de baixa renda alcançadas depende sobretudo de qual demanda o planejador maximiza. Por fim, o excesso de internações evitáveis acompanha a renda, e não a distância: aproximar a UBS pode ser necessário, mas os dados não indicam que baste para reduzir a desigualdade de resultados. Medir as distâncias pela rede, usar a população SUS-dependente como demanda e explicitar o dilema entre eficiência e equidade são as lições centrais deste estudo.

#pagebreak()

= Referências

#set par(first-line-indent: 0pt, hanging-indent: 1.2em, spacing: 0.75em)
#set text(size: 10pt)

Agência Nacional de Saúde Suplementar (ANS). (2026). _Informações consolidadas de beneficiários_, competência dezembro de 2025 [conjunto de dados]. Portal de Dados Abertos da ANS. https://dadosabertos.ans.gov.br/FTP/PDA/informacoes_consolidadas_de_beneficiarios-024/

Alfradique, M. E., Bonolo, P. F., Dourado, I., Lima-Costa, M. F., Macinko, J., Mendonça, C. S., Oliveira, V. B., Sampaio, L. F. R., Simoni, C., & Turci, M. A. (2009). Internações por condições sensíveis à atenção primária: a construção da lista brasileira como ferramenta para medir o desempenho do sistema de saúde (Projeto ICSAP – Brasil). _Cadernos de Saúde Pública_, 25(6), 1337–1349. https://doi.org/10.1590/S0102-311X2009000600016

Anselin, L. (1995). Local indicators of spatial association — LISA. _Geographical Analysis_, 27(2), 93–115. https://doi.org/10.1111/j.1538-4632.1995.tb00338.x

Anselin, L., Bera, A. K., Florax, R., & Yoon, M. J. (1996). Simple diagnostic tests for spatial dependence. _Regional Science and Urban Economics_, 26(1), 77–104. https://doi.org/10.1016/0166-0462(95)02111-6

Apparicio, P., Abdelmajid, M., Riva, M., & Shearmur, R. (2008). Comparing alternative approaches to measuring the geographical accessibility of urban health services: Distance types and aggregation-error issues. _International Journal of Health Geographics_, 7, 7. https://doi.org/10.1186/1476-072X-7-7

Boscoe, F. P., Henry, K. A., & Zdeb, M. S. (2012). A nationwide comparison of driving distance versus straight-line distance to hospitals. _The Professional Geographer_, 64(2), 188–196. https://doi.org/10.1080/00330124.2011.583586

Brasil. Ministério da Saúde. Secretaria de Atenção à Saúde. (2008). Portaria nº 221, de 17 de abril de 2008. Publica a Lista Brasileira de Internações por Condições Sensíveis à Atenção Primária. _Diário Oficial da União_.

Brasil. Ministério da Saúde. (2017). Portaria nº 2.436, de 21 de setembro de 2017. Aprova a Política Nacional de Atenção Básica. _Diário Oficial da União_.

Brasil. Ministério da Saúde. (2024). Portaria GM/MS nº 3.493, de 10 de abril de 2024. Altera a Portaria de Consolidação GM/MS nº 6/2017 para instituir nova metodologia de cofinanciamento federal do Piso de Atenção Primária à Saúde. _Diário Oficial da União_.

Church, R., & ReVelle, C. (1974). The maximal covering location problem. _Papers of the Regional Science Association_, 32(1), 101–118. https://doi.org/10.1007/BF01942293

Delamater, P. L. (2013). Spatial accessibility in suboptimally configured health care systems: A modified two-step floating catchment area (M2SFCA) metric. _Health & Place_, 24, 30–43. https://doi.org/10.1016/j.healthplace.2013.07.012

Hakimi, S. L. (1964). Optimum locations of switching centers and the absolute centers and medians of a graph. _Operations Research_, 12(3), 450–459. https://doi.org/10.1287/opre.12.3.450

IBGE. (2020). _Pesquisa Nacional de Saúde 2019_. Tabela 7575: pessoas que tinham algum plano de saúde médico, por faixas de rendimento mensal domiciliar per capita. Sistema IBGE de Recuperação Automática (SIDRA). https://sidra.ibge.gov.br/tabela/7575

Joseph, A. E., & Bantock, P. R. (1982). Measuring potential physical accessibility to general practitioners in rural areas: A method and case study. _Social Science & Medicine_, 16(1), 85–90. https://doi.org/10.1016/0277-9536(82)90428-2

LeSage, J., & Pace, R. K. (2009). _Introduction to Spatial Econometrics_. Chapman and Hall/CRC.

Luo, W., & Qi, Y. (2009). An enhanced two-step floating catchment area (E2SFCA) method for measuring spatial accessibility to primary care physicians. _Health & Place_, 15(4), 1100–1107. https://doi.org/10.1016/j.healthplace.2009.06.002

Luo, W., & Wang, F. (2003). Measures of spatial accessibility to health care in a GIS environment: Synthesis and a case study in the Chicago region. _Environment and Planning B_, 30(6), 865–884. https://doi.org/10.1068/b29120

Maas, L., Faria, E., & Fernandes, J. (2019). Segregação socioespacial e oferta de serviços de saúde na Região Metropolitana de Belo Horizonte em 2010. _Cadernos Metrópole_, 21(45), 597–618. https://doi.org/10.1590/2236-9996.2019-4511

McGrail, M. R., & Humphreys, J. S. (2009). Measuring spatial accessibility to primary care in rural areas: Improving the effectiveness of the two-step floating catchment area method. _Applied Geography_, 29(4), 533–541. https://doi.org/10.1016/j.apgeog.2008.12.003

Neri, M., & Soares, W. (2002). Desigualdade social e saúde no Brasil. _Cadernos de Saúde Pública_, 18(supl.), S77–S87. https://doi.org/10.1590/S0102-311X2002000700009

Páez, A., Higgins, C. D., & Vivona, S. F. (2019). Demand and level of service inflation in Floating Catchment Area (FCA) methods. _PLOS ONE_, 14(6), e0218773. https://doi.org/10.1371/journal.pone.0218773

Penchansky, R., & Thomas, J. W. (1981). The concept of access: Definition and relationship to consumer satisfaction. _Medical Care_, 19(2), 127–140. https://doi.org/10.1097/00005650-198102000-00001

Pereira, R. H. M., Braga, C. K. V., Servo, L. M., Serra, B., Amaral, P., Gouveia, N., & Paez, A. (2021). Geographic access to COVID-19 healthcare in Brazil using a balanced float catchment area approach. _Social Science & Medicine_, 273, 113773. https://doi.org/10.1016/j.socscimed.2021.113773

Pereira, R. H. M., Braga, C. K. V., Herszenhut, D., Saraiva, M., & Tomasiello, D. B. (2022). _Estimativas de acessibilidade a empregos e serviços públicos via transporte ativo, público e privado nas vinte maiores cidades do Brasil no período 2017–2019_ (Texto para Discussão nº 2800). Ipea. https://doi.org/10.38116/td2800

ReVelle, C. S., & Swain, R. W. (1970). Central facilities location. _Geographical Analysis_, 2(1), 30–42. https://doi.org/10.1111/j.1538-4632.1970.tb00142.x

Rocha, T. A. H., Almeida, D. G., Amaral, P. V. M., Silva, N. C., Thomaz, E. B. A. F., Queiroz, R. C. S., Barbosa, A. C. Q., & Vissoci, J. R. N. (2019). Proposta de metodologia para estimar a área de cobertura potencial por equipes de atenção primária. _Revista Panamericana de Salud Pública_, 43, e47. https://doi.org/10.26633/RPSP.2019.47

Shahid, R., Bertazzon, S., Knudtson, M. L., & Ghali, W. A. (2009). Comparison of distance measures in spatial analytical modeling for health service planning. _BMC Health Services Research_, 9, 200. https://doi.org/10.1186/1472-6963-9-200

Starfield, B., Shi, L., & Macinko, J. (2005). Contribution of primary care to health systems and health. _The Milbank Quarterly_, 83(3), 457–502. https://doi.org/10.1111/j.1468-0009.2005.00409.x

Tomasiello, D. B., Vieira, J. P. B., Parga, J. P. F. A., Servo, L. M. S., & Pereira, R. H. M. (2024). Racial and income inequalities in access to healthcare in Brazilian cities. _Journal of Transport & Health_, 34, 101722. https://doi.org/10.1016/j.jth.2023.101722

Travassos, C., Oliveira, E. X. G., & Viacava, F. (2006). Desigualdades geográficas e sociais no acesso aos serviços de saúde no Brasil: 1998 e 2003. _Ciência & Saúde Coletiva_, 11(4), 975–986. https://doi.org/10.1590/S1413-81232006000400019

Tudor Hart, J. (1971). The inverse care law. _The Lancet_, 297(7696), 405–412. https://doi.org/10.1016/S0140-6736(71)92410-X

Wan, N., Zou, B., & Sternberg, T. (2012). A three-step floating catchment area method for analyzing spatial access to health services. _International Journal of Geographical Information Science_, 26(6), 1073–1089. https://doi.org/10.1080/13658816.2011.624987

Wang, F. (2012). Measurement, optimization, and impact of health care accessibility: A methodological review. _Annals of the Association of American Geographers_, 102(5), 1104–1112. https://doi.org/10.1080/00045608.2012.657146

#set text(size: 11pt)
#set par(hanging-indent: 0pt)

= Apêndice

#figure(image(fig + "figA1_decaimento.png", width: 55%), placement: none,
  caption: [Função de decaimento gaussiana $w(d) = exp[-beta (d\/d_0)^2]$ com $d_0 = 2$ km, para três valores de $beta$. O cenário base usa $beta = 1$: uma UBS no limite do raio recebe peso $e^(-1) approx 0,37$.],
) <fig:decaimento>
