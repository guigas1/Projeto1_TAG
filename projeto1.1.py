# ==============================
# IMPORTS
# ==============================
import networkx as nx
import pandas as pd
import random
import matplotlib.pyplot as plt

# ==============================
# 1. CARREGAR O GRAFO COMPLETO
# ==============================
G_completo = nx.read_edgelist(
    'facebook_combined.txt',
    create_using=nx.Graph(),
    nodetype=int
)

print(f'Grafo carregado: {G_completo.number_of_nodes()} nós, {G_completo.number_of_edges()} arestas.')

# ==============================
# 2. AMOSTRAGEM DE 200 NÓS (BFS ALEATÓRIO)
# ==============================
random.seed()

no_inicial = random.choice(list(G_completo.nodes()))
nos_amostrados = set([no_inicial])
fila = [no_inicial]

while len(nos_amostrados) < 200 and fila:
    no_atual = fila.pop(0)
    vizinhos = list(G_completo.neighbors(no_atual))
    random.shuffle(vizinhos)

    for vizinho in vizinhos:
        if vizinho not in nos_amostrados:
            nos_amostrados.add(vizinho)
            fila.append(vizinho)

            if len(nos_amostrados) >= 200:
                break

G_amostrado = G_completo.subgraph(nos_amostrados).copy()

print(f'Grafo gerado: {G_amostrado.number_of_nodes()} nós e {G_amostrado.number_of_edges()} arestas.')

# ==============================
# 3. DETECÇÃO DE COMUNIDADES (LOUVAIN)
# ==============================
comunidades = nx.community.louvain_communities(G_amostrado)

mapa_comunidades = {}
for i, comunidade in enumerate(comunidades):
    for no in comunidade:
        mapa_comunidades[no] = i

# ==============================
# 4. MÉTRICAS DE CENTRALIDADE
# ==============================
grau_centralidade = nx.degree_centrality(G_amostrado)
intermediacao = nx.betweenness_centrality(G_amostrado)
proximidade = nx.closeness_centrality(G_amostrado)

# Autovetor com tratamento de erro
try:
    autovetor = nx.eigenvector_centrality(G_amostrado, max_iter=1000)
except nx.PowerIterationFailedConvergence:
    autovetor = nx.eigenvector_centrality(G_amostrado, max_iter=5000, tol=1e-03)

# ==============================
# 5. DATAFRAME COM TODAS AS MÉTRICAS
# ==============================
df_metricas = pd.DataFrame({
    'nó': list(G_amostrado.nodes()),
    'comunidade': [mapa_comunidades[no] for no in G_amostrado],
    'grau_centralidade': [grau_centralidade[no] for no in G_amostrado],
    'intermediacao': [intermediacao[no] for no in G_amostrado],
    'proximidade': [proximidade[no] for no in G_amostrado],
    'autovetor': [autovetor[no] for no in G_amostrado]
})

print("\nResumo das métricas:")
print(df_metricas.head())

# ==============================
# 6. IDENTIFICAR NÓS MAIS IMPORTANTES
# ==============================
print("\nTop 5 por grau de centralidade:")
print(df_metricas.sort_values(by='grau_centralidade', ascending=False).head())

print("\nTop 5 por intermediação:")
print(df_metricas.sort_values(by='intermediacao', ascending=False).head())

print("\nTop 5 por proximidade:")
print(df_metricas.sort_values(by='proximidade', ascending=False).head())

print("\nTop 5 por autovetor:")
print(df_metricas.sort_values(by='autovetor', ascending=False).head())

# ==============================
# 7. VISUALIZAÇÃO DO GRAFO
# ==============================
plt.figure(figsize=(10, 8))

pos = nx.spring_layout(G_amostrado, seed=42)

cores = [mapa_comunidades[no] for no in G_amostrado.nodes()]

# tamanho proporcional ao grau
tamanhos = [grau_centralidade[no] * 2000 for no in G_amostrado.nodes()]

nx.draw(
    G_amostrado,
    pos,
    node_color=cores,
    node_size=tamanhos,
    with_labels=False,
    cmap=plt.cm.tab10
)

plt.title("Grafo com Comunidades (cores) e Grau (tamanho)")
plt.show()

# ==============================
# 8. DESTACAR TOP NÓS (EXEMPLO: GRAU)
# ==============================
top_nos = df_metricas.sort_values(by='grau_centralidade', ascending=False).head(5)['nó']

plt.figure(figsize=(10, 8))

nx.draw(G_amostrado, pos, node_color='lightgray', node_size=100)

nx.draw_networkx_nodes(
    G_amostrado,
    pos,
    nodelist=top_nos,
    node_color='red',
    node_size=300,
    label='Top grau'
)

nx.draw_networkx_labels(
    G_amostrado,
    pos,
    labels={no: no for no in top_nos}
)

plt.title("Top 5 nós por Grau de Centralidade")
plt.legend()
plt.show()

# ==============================
# 9. EXPORTAR PARA GEPHI
# ==============================
nx.set_node_attributes(G_amostrado, mapa_comunidades, 'comunidade')
nx.set_node_attributes(G_amostrado, grau_centralidade, 'grau_centralidade')
nx.set_node_attributes(G_amostrado, intermediacao, 'intermediacao')
nx.set_node_attributes(G_amostrado, proximidade, 'proximidade')
nx.set_node_attributes(G_amostrado, autovetor, 'autovetor')

nx.write_graphml(G_amostrado, 'grafo_final.graphml')

print("\nArquivo exportado para Gephi: grafo_final.graphml")