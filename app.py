import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import pydeck as pdk

"""
# Instituto INFNET
## Desenvolvimento Front-End com Python (com Streamlit) - TP2

### Aluno: Gabriel Paulino Pereira
### Turma: Ciência de Dados
### Entrega: 24/08/2026

"""

"""
# 1. Importância da Visualização de Dados: Explique a importância da visualização de dados no contexto de uma pandemia como a COVID-19. Como essas visualizações podem ajudar gestores de saúde pública e a população em geral a tomar decisões informadas?"

Para Gestores de Saúde Pública

    Alocação Eficiente de Recursos: Gráficos e mapas de calor permitem identificar
    em tempo real o avanço de surtos, facilitando o direcionamento estratégico
    de insumos escassos, como respiradores, leitos de UTI, insumos hospitalares
    e equipes médicas para regiões críticas.

    Avaliação e Formulação de Políticas: Acompanhar a curva de contágio ao longo
    do tempo possibilita mensurar a eficácia de intervenções governamentais (como
    restrições de circulação, momentos de lockdown ou campanhas de vacinação) e 
    reajustar medidas restritivas com base em dados empíricos.

    Previsão e Modelagem: A análise visual de tendências epidemiológicas auxilia
    na antecipação de picos de contágio e na estimativa da taxa de ocupação do
    sistema hospitalar, reduzindo o risco de colapso de atendimento.

Para a População em Geral

    Compreensão do Risco Individual e Coletivo: Indicadores visuais claros (como
    variação percentual de casos e médias móveis) tornam conceitos epidemiológicos 
    abstratos inteligíveis para o público não especialista, aumentando a adesão a 
    medidas preventivas e vacinação.

    Mitigação da Desinformação: Painéis oficiais e atualizados oferecem uma fonte 
    central de verdade, reduzindo a propagação de dados distorcidos ou notícias 
    falsas sobre o estado da pandemia.

    Transparência Governamental: A disponibilização pública de dashboards fomenta 
    a confiança nas decisões tomadas pelas autoridades, evidenciando os critérios 
    técnicos que fundamentam medidas sanitárias.

"""

"""
# 2. Gráfico de Barras com Streamlit: Usando os dados de casos novos de COVID-19 por semana epidemiológica de notificação, crie um gráfico de barras em Streamlit que mostre a evolução semanal dos casos em um determinado estado. Indique o estado escolhido e explique sua escolha.

"""

# Configuro o título geral da aplicação e a disposição da página no Streamlit
st.set_page_config(page_title="Painel COVID-19 Brasil 2025", layout="wide")

st.title("Painel Epidemiológico - COVID-19 (Dados de 2025)")

# Crio uma função com cache para otimizar o carregamento dos dados pesados 
# e evitar releituras desnecessárias
@st.cache_data
def carregar_e_tratar_dados():
    # Defino os caminhos dos dois arquivos CSV referentes ao ano de 2025
    caminho_parte1 = "HIST_PAINEL_COVIDBR_2025_Parte1_05set2025.csv"
    caminho_parte2 = "HIST_PAINEL_COVIDBR_2025_Parte2_05set2025.csv"
    
    # Realizo a leitura dos dois CSVs informando o separador ponto e vírgula
    df1 = pd.read_csv(caminho_parte1, sep=";")
    df2 = pd.read_csv(caminho_parte2, sep=";")
    
    # Concateno os dois conjuntos de dados para formar a base completa de 2025
    df_completo = pd.concat([df1, df2], ignore_index=True)
    
    # Converto a coluna de data para o formato datetime correto
    df_completo['data'] = pd.to_datetime(df_completo['data'])
    
    # Garanto que as colunas numéricas essenciais estejam tratadas devidamente
    df_completo['casosNovos'] = pd.to_numeric(df_completo['casosNovos'], errors='coerce').fillna(0)
    df_completo['semanaEpi'] = pd.to_numeric(df_completo['semanaEpi'], errors='coerce')
    
    return df_completo

# Carrego a base unificada de dados
df = carregar_e_tratar_dados()

# -----------------------------------------------------------------------------
# EXERCÍCIO: Gráfico de Barras com Streamlit (Casos Novos por Semana Epi no RJ)
# -----------------------------------------------------------------------------

st.header("Evolução Semanal de Casos Novos no Rio de Janeiro")

st.write(
    "Escolho o estado do Rio de Janeiro (RJ) para esta análise devido à sua elevada "
    "densidade populacional, grande fluxo urbano e relevância no cenário nacional, "
    "permitindo observar claramente o comportamento do contágio por semana epidemiológica."
)

# Filtro os dados apenas para os registros estaduais do Rio de Janeiro
# Nos dados do Ministério da Saúde, o registro consolidado do estado possui a 
# coluna 'municipio' nula
df_rj = df[(df['estado'] == 'RJ') & (df['municipio'].isna())].copy()

# Agrupo o total de casos novos por semana epidemiológica de notificação
df_rj_semanal = df_rj.groupby('semanaEpi')['casosNovos'].sum().reset_index()

# Ordeno pelas semanas epidemiológicas para garantir a sequência correta no gráfico
df_rj_semanal = df_rj_semanal.sort_values('semanaEpi')

# Renomeio e estabeleço a semana epidemiológica como índice para renderização 
# nativa no Streamlit
df_rj_semanal_chart = df_rj_semanal.set_index('semanaEpi')
df_rj_semanal_chart.columns = ['Casos Novos']

# Ploto o gráfico de barras nativo usando a função do Streamlit
st.bar_chart(df_rj_semanal_chart)

"""
# 3. Gráfico de Linha com Streamlit: Crie um gráfico de linha utilizando Streamlit para representar o número de óbitos acumulados por COVID-19 ao longo das semanas epidemiológicas de notificação para todo o Brasil. Explique como a curva de óbitos acumulados pode ser interpretada.

A curva de valores acumulados reflete a soma progressiva de mortes registradas 
ao longo do tempo. Devido à sua natureza cumulativa, possui propriedades 
analíticas específicas:

    Inclinabilidade e Velocidade de Crescimento: O comportamento da inclinação 
    (a rampa do gráfico) indica a gravidade do momento epidemiológico. Um trecho 
    íngreme sinaliza uma aceleração no registro diário e semanal de mortes (alta 
    taxa de mortalidade em curto período). Já um platô (linha horizontal) aponta 
    para a desaceleração acentuada do contágio e da mortalidade severa.

    Caráter Estritamente Monotônico Crescente: Por se tratar de um total 
    acumulado, a curva nunca decresce; ela cresce continuamente ou se estabiliza.

    Volume Acumulado da Crise: Permite visualizar a dimensão global do impacto 
    da doença no país ao longo das semanas epidemiológicas do ano de 2025, 
    servindo de base para estimar o impacto histórico e a carga sustentada sobre 
    a saúde pública.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Gráfico de Linha com Streamlit (Óbitos Acumulados no Brasil) 
# -----------------------------------------------------------------------------

st.header("Evolução dos Óbitos Acumulados por COVID-19 no Brasil (2025)")

st.write(
    "A curva de óbitos acumulados representa a evolução do total de mortes registradas ao longo "
    "das semanas epidemiológicas. Para evidenciar o crescimento ao longo do ano de 2025, "
    "calculo o acumulado a partir das notificações do próprio ano, permitindo visualizar "
    "a inclinação e o ritmo de crescimento de forma clara sem distorções de escala."
)

# Filtro os registros consolidados de todo o Brasil (onde a coluna 'regiao' é 'Brasil')
df_brasil = df[df['regiao'] == 'Brasil'].copy()

# Agrupo o total de óbitos novos registrados em cada semana epidemiológica
df_brasil_semanal = df_brasil.groupby('semanaEpi')['obitosNovos'].sum().reset_index()

# Ordeno cronologicamente pelas semanas epidemiológicas
df_brasil_semanal = df_brasil_semanal.sort_values('semanaEpi')

# Recalculo o acumulado do ano de 2025 aplicando a soma cumulativa (cumsum) sobre os óbitos novos
df_brasil_semanal['obitosAcumulados2025'] = df_brasil_semanal['obitosNovos'].cumsum()

# Utilizo o Plotly Express para gerar um gráfico de linha interativo com eixo Y ajustado dinamicamente
fig_obitos = px.line(
    df_brasil_semanal,
    x='semanaEpi',
    y='obitosAcumulados2025',
    labels={
        'semanaEpi': 'Semana Epidemiológica',
        'obitosAcumulados2025': 'Óbitos Acumulados em 2025'
    },
    markers=True
)

# Ajusto a formatação do layout do gráfico
fig_obitos.update_traces(line_color='#E74C3C', line_width=3)
fig_obitos.update_layout(
    xaxis=dict(dtick=1),
    hovermode="x unified"
)

# Renderizo o gráfico no Streamlit
st.plotly_chart(fig_obitos, use_container_width=True)

"""
# 4. Gráfico de Área com Streamlit: Utilizando os dados de casos acumulados por COVID-19, crie um gráfico de área em Streamlit para comparar a evolução dos casos em três estados diferentes. Explique as diferenças observadas entre os estados escolhidos.

Estados escolhidos: São Paulo (SP), Rio de Janeiro (RJ) e Amazonas (AM).

Justificativa e análise das diferenças:

    São Paulo (SP): Apresenta o maior volume absoluto de casos acumulados devido à sua 
    imensa população e ao papel de hub econômico e de transporte, o que reflete uma 
    curva de área predominantemente mais alta e com volume expressivo.

    Rio de Janeiro (RJ): Apresenta um volume intermediário, característico de um estado 
    com alta densidade demográfica na região metropolitana, mas com população total 
    inferior à de São Paulo.

    Amazonas (AM): Apresenta um volume absoluto menor em comparação aos dois estados do 
    Sudeste devido ao tamanho populacional, porém possui relevância epidemiológica pelas 
    particularidades logísticas e geográficas da Região Norte.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Gráfico de Área com Streamlit (Comparativo entre 3 Estados)
# -----------------------------------------------------------------------------

st.header("Evolução Comparativa de Casos Acumulados em 2025: SP, RJ e AM")

st.write(
    "A comparação por gráfico de área permite analisar o volume acumulado e a participação "
    "relativa de diferentes estados no avanço da doença durante o ano de 2025. "
    "São Paulo lidera em volume absoluto devido ao contingente populacional, seguido pelo "
    "Rio de Janeiro, enquanto o Amazonas apresenta volumes absolutos menores devido à sua "
    "menor densidade demográfica total."
)

# Defino a lista dos três estados selecionados para a análise comparativa
estados_selecionados = ['SP', 'RJ', 'AM']

# Filtro os registros estaduais das Unidades Federativas escolhidas
# Mantenho a condição de 'municipio' nulo para pegar apenas o consolidado do estado
df_estados = df[
    (df['estado'].isin(estados_selecionados)) & 
    (df['municipio'].isna())
].copy()

# Agrupo os casos novos por semana epidemiológica e por estado
df_estados_semanal = df_estados.groupby(['semanaEpi', 'estado'])['casosNovos'].sum().reset_index()

# Ordeno cronologicamente pelas semanas epidemiológicas
df_estados_semanal = df_estados_semanal.sort_values('semanaEpi')

# Recalculo a evolução do acumulado de 2025 para cada estado utilizando a soma cumulativa
df_estados_semanal['casosAcumulados2025'] = df_estados_semanal.groupby('estado')['casosNovos'].cumsum()

# Pivot do DataFrame para reestruturar as colunas por estado, facilitando a plotagem em área
df_area = df_estados_semanal.pivot(
    index='semanaEpi', 
    columns='estado', 
    values='casosAcumulados2025'
).fillna(0)

# Ploto o gráfico de área nativo do Streamlit comparando os três estados
st.area_chart(df_area)

"""
# 5. Mapa com Streamlit: Crie um mapa interativo utilizando a função st.map do Streamlit que mostre a distribuição dos casos acumulados de COVID-19 por município em um estado específico. Explique como esse tipo de visualização pode ajudar na análise geográfica da pandemia.

A visualização espacializada por municípios permite identificar padrões de difusão 
territorial da doença que gráficos agregados ou tabelas numéricas não conseguem 
evidenciar:

    Detecção de Clusters e Manchas Quentes (Hotspots): O mapa permite localizar 
    rapidamente aglomerações urbanas ou regiões com maior concentração de contágio, 
    evidenciando se a transmissão está focada em regiões metropolitanas ou se avança 
    em direção ao interior.

    Apoio à Logística de Saúde Regional: Facilita o planejamento de redes de atendimento 
    descentralizadas, auxiliando na transferência de pacientes entre municípios vizinhos 
    e no direcionamento estratégico de unidades móveis de testagem e vacinação.

    Compreensão dos Corredores de Transmissão: Permite correlacionar o fluxo populacional 
    entre cidades vizinhas (como o deslocamento pendular de trabalhadores) com a expansão 
    da doença, apoiando decisões de contenção regional integrada.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Mapa com Streamlit (Distribuição por Município no RJ) 
# -----------------------------------------------------------------------------

st.header("Distribuição Geográfica de Casos de COVID-19 no Rio de Janeiro")

st.write(
    "A análise de dados georreferenciados possibilita mapear a dispersão do vírus nos municípios. "
    "A visualização no mapa auxilia na identificação de polos urbanos de alta contaminação "
    "e orienta a tomada de decisão para políticas sanitárias regionalizadas."
)

# Filtro os registros de 2025 para o estado do Rio de Janeiro focando nos municípios
df_rj_mun = df[(df['estado'] == 'RJ') & (df['municipio'].notna())].copy()

# Agrupo o total de casos novos registrados no ano por município
df_rj_mun_total = df_rj_mun.groupby('municipio')['casosNovos'].sum().reset_index()

# Mapeio as coordenadas geográficas (latitude e longitude) das principais cidades do RJ
coordenadas_rj = {
    'Rio de Janeiro': {'lat': -22.9068, 'lon': -43.1729},
    'Niterói': {'lat': -22.8833, 'lon': -43.1036},
    'Duque de Caxias': {'lat': -22.7856, 'lon': -43.3117},
    'Nova Iguaçu': {'lat': -22.7592, 'lon': -43.4511},
    'Campos dos Goytacazes': {'lat': -21.7545, 'lon': -41.3244},
    'Petrópolis': {'lat': -22.5050, 'lon': -43.1788},
    'Volta Redonda': {'lat': -22.5231, 'lon': -44.1041},
    'Macaé': {'lat': -22.3708, 'lon': -41.7869},
    'Cabo Frio': {'lat': -22.8892, 'lon': -42.0268},
    'Angra dos Reis': {'lat': -23.0067, 'lon': -44.3181}
}

# Associo as coordenadas geográficas da lista ao DataFrame de municípios
df_rj_mun_total['lat'] = df_rj_mun_total['municipio'].map(lambda m: coordenadas_rj.get(m, {}).get('lat'))
df_rj_mun_total['lon'] = df_rj_mun_total['municipio'].map(lambda m: coordenadas_rj.get(m, {}).get('lon'))

# Removo os municípios sem coordenadas mapeadas
df_mapa = df_rj_mun_total.dropna(subset=['lat', 'lon']).copy()

# Aplico a raiz quadrada nos casos para normalizar o tamanho dos círculos no mapa,
# evitando que a capital sobreponha e cubra visualmente as demais cidades
df_mapa['tamanho_normalizado'] = np.sqrt(df_mapa['casosNovos']) * 50

# Ploto o mapa com os tamanhos ajustados e bem distribuídos
st.map(df_mapa, latitude='lat', longitude='lon', size='tamanho_normalizado')

"""
# 6. Visualização com Matplotlib: Utilize a biblioteca Matplotlib para criar um gráfico de barras que mostre a comparação entre os casos novos e os óbitos novos de COVID-19 por estado na semana epidemiológica mais recente disponível. Explique o que os dados sugerem sobre a relação entre casos e óbitos.

A comparação direta entre novos casos e novos óbitos por estado em uma mesma semana 
epidemiológica oferece insights cruciais sobre o comportamento da doença:

    Letalidade e Subnotificação: A proporção entre mortes e contágios reflete tanto a 
    gravidade das variantes em circulação quanto a capacidade de testagem de cada unidade 
    federativa. Estados com alto número de óbitos em relação ao número de casos podem 
    indicar subnotificação de casos leves ou maior sobrecarga na rede de assistência hospitalar.

    Defasagem Temporal (Lag Epidemiológico): Em dinâmicas de infecção, o aumento nos 
    óbitos costuma ocorrer de duas a três semanas após o pico de casos novos. Portanto, 
    na semana epidemiológica mais recente, a taxa de letalidade aparente pode variar 
    conforme a fase da curva em que cada estado se encontra.

"""


# -----------------------------------------------------------------------------
# EXERCÍCIO: Visualização com Matplotlib (Casos vs. Óbitos na Última Semana Valida)
# -----------------------------------------------------------------------------

st.header("Comparativo: Casos Novos vs. Óbitos Novos por Estado (Última Semana Validada)")

st.write(
    "Este gráfico de barras agrupadas compara os registros de contágio e fatalidades "
    "na semana epidemiológica mais recente que possui dados consolidados na base. A relação entre essas "
    "duas variáveis auxilia na identificação de disparidades regionais de testagem e gravidade."
)

# Filtro os dados consolidados estaduais (municipio nulo e regiao diferente de 'Brasil')
df_estados_semanal = df[
    (df['municipio'].isna()) & 
    (df['regiao'] != 'Brasil')
].copy()

# Agrupo por semana epidemiológica para verificar quais semanas possuem registros válidos
semanas_com_dados = df_estados_semanal.groupby('semanaEpi')['casosNovos'].sum()

# Identifico a última semana epidemiológica com registros maiores que zero
ultima_semana_valida = semanas_com_dados[semanas_com_dados > 0].index.max()

# Filtro os registros estaduais da última semana válida identificada
df_ultima_semana = df_estados_semanal[df_estados_semanal['semanaEpi'] == ultima_semana_valida].copy()

# Agrupo por estado somando os casos novos e óbitos novos registrados na semana
df_comp = df_ultima_semana.groupby('estado')[['casosNovos', 'obitosNovos']].sum().reset_index()

# Ordeno os estados pelo volume de casos novos para organizar a visualização
df_comp = df_comp.sort_values('casosNovos', ascending=False)

# Configuro a figura e os eixos do Matplotlib
fig, ax1 = plt.subplots(figsize=(14, 6))

# Defino as posições das barras no eixo X
x = np.arange(len(df_comp['estado']))
largura = 0.4

# Ploto as barras de casos novos no primeiro eixo Y (esquerda)
barras_casos = ax1.bar(x - largura/2, df_comp['casosNovos'], largura, label='Casos Novos', color='#3498DB')
ax1.set_ylabel('Casos Novos', color='#3498DB', fontsize=12)
ax1.tick_params(axis='y', labelcolor='#3498DB')
ax1.set_xticks(x)
ax1.set_xticklabels(df_comp['estado'], rotation=45)

# Crio o segundo eixo Y (direita) para plotar os óbitos novos
ax2 = ax1.twinx()
barras_obitos = ax2.bar(x + largura/2, df_comp['obitosNovos'], largura, label='Óbitos Novos', color='#E74C3C')
ax2.set_ylabel('Óbitos Novos', color='#E74C3C', fontsize=12)
ax2.tick_params(axis='y', labelcolor='#E74C3C')

# Defino o título informando a semana válida carregada
plt.title(f'Casos Novos e Óbitos Novos por Estado - Semana Epidemiológica {int(ultima_semana_valida)}', fontsize=14)
fig.tight_layout()

# Renderizo a figura dentro do Streamlit
st.pyplot(fig)

"""
# 7. Boxplot com Seaborn: Usando a biblioteca Seaborn, crie um boxplot que compare a distribuição dos casos novos de COVID-19 por semana epidemiológica entre três regiões do Brasil (Norte, Nordeste, Sudeste). Explique as principais diferenças observadas.

    Diferenças Regionais: A Região Sudeste tende a apresentar uma mediana mais 
    elevada e maior dispersão absoluta devido ao seu elevado contingente populacional e 
    densidade urbana. As regiões Nordeste e Norte tendem a apresentar medianas absolutas 
    menores, porém com variações percentuais expressivas e presença de picos pontuais 
    vinculados à dinâmica de transmissão regional.

"""


# -----------------------------------------------------------------------------
# EXERCÍCIO: Boxplot com Seaborn (Comparativo entre Norte, Nordeste e Sudeste)
# -----------------------------------------------------------------------------

st.header("Distribuição Semanal de Casos Novos por Região (Norte, Nordeste e Sudeste)")

st.write(
    "O boxplot permite comparar a mediana, a dispersão (amplitude interquartil) e a presenca de "
    "outliers no número de casos novos semanais registrados ao longo de 2025 entre as três regiões. "
    "Isso evidencia a assimetria e a variabilidade do contágio em cada contexto regional."
)

# Defino as três regiões 
regioes_selecionadas = ['Norte', 'Nordeste', 'Sudeste']

# Filtro os registros estaduais pertencentes às três regiões
# Mantenho o filtro de 'municipio' nulo para trabalhar com os consolidados dos estados de cada região
df_regioes = df[
    (df['regiao'].isin(regioes_selecionadas)) & 
    (df['municipio'].isna())
].copy()

# Agrupo o total de casos novos por semana epidemiológica e por região
df_box = df_regioes.groupby(['semanaEpi', 'regiao'])['casosNovos'].sum().reset_index()

# Configuro a figura do Matplotlib
fig_box, ax = plt.subplots(figsize=(10, 6))

# Ploto o boxplot utilizando a biblioteca Seaborn
sns.boxplot(
    data=df_box, 
    x='regiao', 
    y='casosNovos', 
    palette='Set2', 
    ax=ax,
    fliersize=5
)

# Configuro títulos e rótulos dos eixos
ax.set_title('Distribuição Semanal dos Casos Novos por Região (2025)', fontsize=14)
ax.set_xlabel('Região', fontsize=12)
ax.set_ylabel('Casos Novos por Semana', fontsize=12)
ax.grid(axis='y', linestyle='--', alpha=0.7)

# Renderizo a figura criada com Seaborn dentro do Streamlit
st.pyplot(fig_box)

"""
# 8. Gráfico de Área com Altair: Crie um gráfico de área em Altair para mostrar a evolução dos casos novos de COVID-19 por semana epidemiológica de notificação em uma determinada região do Brasil. Explique a escolha da região e as tendências observadas nos dados.

    Região Escolhida: Região Sul.

    Justificativa e Análise das Tendências: Escolho a Região Sul devido às suas características 
    de clima temperado e acentuada sazonalidade térmica. Em análises epidemiológicas de 
    infecções respiratórias, as regiões de clima mais frio costumam apresentar variações bem 
    marcadas na dinâmica de contágio durante períodos de menor temperatura, tornando o 
    acompanhamento das semanas epidemiológicas por meio de um gráfico de área bastante 
    informativo para visualizar a aceleração e a retração dos casos novos ao longo de 2025.

"""


# -----------------------------------------------------------------------------
# EXERCÍCIO: Gráfico de Área com Altair (Região Sul)
# -----------------------------------------------------------------------------

st.header("Evolução Semanal de Casos Novos na Região Sul (Altair)")

st.write(
    "Escolho a Região Sul devido ao seu padrão de sazonalidade e clima temperado, "
    "fatores que influenciam diretamente a circulação de vírus respiratórios. "
    "O gráfico de área construído via Altair destaca o volume contínuo de contágios "
    "e facilita a identificação de semanas com maior taxa de transmissão."
)

# Filtro os registros estaduais pertencentes à Região Sul
# Garanto o uso das linhas consolidadas dos estados aplicando o filtro de 'municipio' nulo
df_sul = df[
    (df['regiao'] == 'Sul') & 
    (df['municipio'].isna())
].copy()

# Agrupo o total de casos novos registrados por semana epidemiológica
df_sul_semanal = df_sul.groupby('semanaEpi')['casosNovos'].sum().reset_index()

# Ordeno cronologicamente pelas semanas epidemiológicas
df_sul_semanal = df_sul_semanal.sort_values('semanaEpi')

# Construo o gráfico de área declarativo utilizando a biblioteca Altair
grafico_area_altair = alt.Chart(df_sul_semanal).mark_area(
    color='#2ECC71',
    opacity=0.6,
    line={'color': '#27AE60', 'size': 2}
).encode(
    x=alt.X('semanaEpi:O', title='Semana Epidemiológica'),
    y=alt.Y('casosNovos:Q', title='Casos Novos Registrados'),
    tooltip=[
        alt.Tooltip('semanaEpi:O', title='Semana Epi'),
        alt.Tooltip('casosNovos:Q', title='Casos Novos', format=',d')
    ]
).properties(
    width='container',
    height=400,
    title='Casos Novos por Semana Epidemiológica - Região Sul (2025)'
).interactive()

# Renderizo o gráfico do Altair na interface do Streamlit
st.altair_chart(grafico_area_altair, use_container_width=True)


"""
# 9. Heatmap com Altair: Desenvolva um heatmap em Altair que mostre a correlação entre casos novos, óbitos novos e leitos hospitalares ocupados (caso os dados estejam disponíveis) em um determinado estado. Explique as possíveis correlações observadas.

A análise do heatmap revela uma forte associação positiva entre casos novos e óbitos 
novos (0,83), mostrando que o surgimento de infecções impacta diretamente a mortalidade. 
Já os dados acumulados mantêm correlação perfeita entre si (1,00) por representarem o 
saldo histórico, enquanto a semana epidemiológica apresenta correlação nula com novos 
registros, indicando a ausência de um padrão linear ao longo do tempo.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Heatmap de Correlação com Altair (Estado de São Paulo)
# -----------------------------------------------------------------------------

st.header("Matriz de Correlação Epidemiológica em São Paulo (Altair)")

st.write(
    "O heatmap exibe o coeficiente de correlação de Pearson entre as variáveis "
    "de notificação no estado de São Paulo. Valores próximos de 1 indicam forte "
    "associação positiva entre o surgimento de novos casos e o registro de fatalidades."
)

# Filtro os registros estaduais para o estado de São Paulo (SP)
df_sp = df[
    (df['estado'] == 'SP') & 
    (df['municipio'].isna())
].copy()

# Seleciono as colunas numéricas de interesse para o cálculo da correlação
colunas_interesse = ['semanaEpi', 'casosNovos', 'obitosNovos', 'casosAcumulado', 'obitosAcumulado']
df_sp_corr = df_sp[colunas_interesse].corr().reset_index()

# Transformo a matriz quadrada de correlação em um formato longo (melted) para alimentarmos o Altair
df_sp_corr_melted = df_sp_corr.melt(
    id_vars='index', 
    var_name='variavel_2', 
    value_name='correlacao'
)
df_sp_corr_melted.rename(columns={'index': 'variavel_1'}, inplace=True)

# Arredondo os valores de correlação para duas casas decimais
df_sp_corr_melted['correlacao_formatada'] = df_sp_corr_melted['correlacao'].round(2)

# Construo o mapa de retângulos (heatmap) via Altair
base = alt.Chart(df_sp_corr_melted).encode(
    x=alt.X('variavel_1:N', title='Variável A'),
    y=alt.Y('variavel_2:N', title='Variável B')
)

heatmap = base.mark_rect().encode(
    color=alt.Color(
        'correlacao:Q', 
        scale=alt.Scale(scheme='viridis'), 
        title='Correlação de Pearson'
    ),
    tooltip=[
        alt.Tooltip('variavel_1:N', title='Var 1'),
        alt.Tooltip('variavel_2:N', title='Var 2'),
        alt.Tooltip('correlacao_formatada:Q', title='Coeficiente')
    ]
)

# Adiciono os rótulos de texto com os valores exatos dentro de cada célula do heatmap
texto = base.mark_text(baseline='middle').encode(
    text='correlacao_formatada:N',
    color=alt.condition(
        alt.datum.correlacao > 0.5,
        alt.value('white'),
        alt.value('black')
    )
)

# Combino a camada do mapa de calor com a camada de texto
grafico_heatmap = (heatmap + texto).properties(
    width='container',
    height=450,
    title='Matriz de Correlação de Pearson - SP (2025)'
)

# Renderizo o gráfico no Streamlit
st.altair_chart(grafico_heatmap, use_container_width=True)

"""
# 10. Gráfico de Pizza com Plotly: Usando Plotly, crie um gráfico de pizza (pie chart) que mostre a distribuição percentual dos casos acumulados de COVID-19 entre as cinco regiões do Brasil. Explique o que os dados revelam sobre a distribuição geográfica dos casos.

O gráfico de pizza (ou setor) permite visualizar a participação relativa de cada uma 
das cinco regiões brasileiras no total acumulado de contágios:

    Concentração no Sudeste e Nordeste: Historicamente, a Região Sudeste concentra a 
    maior porcentagem de casos acumulados do país, impulsionada pelo seu elevado 
    contingente populacional e pela alta densidade demográfica. A Região Nordeste 
    tende a figurar na sequência, acompanhando sua representatividade demográfica.

    Proporcionalidade Demográfica: As regiões Sul, Centro-Oeste e Norte completam a 
    distribuição com fatias menores do percentual total. A análise dessa distribuição 
    revela que o volume absoluto de infecções acumuladas ao longo de 2025 guarda 
    forte relação com a distribuição populacional do território brasileiro, e não 
    com picos isolados de contágio.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Gráfico de Pizza com Plotly (Distribuição por Região) 
# -----------------------------------------------------------------------------

st.header("Distribuição Percentual de Casos Acumulados por Região (Plotly)")

st.write(
    "Este gráfico de pizza exibe a proporção relativa do total de casos de COVID-19 registrados "
    "em 2025 entre as cinco regiões do Brasil. A distribuição evidencia como a carga epidemiológica "
    "se divide pelo território nacional proporcionalmente ao peso demográfico regional."
)

# Defino as cinco regiões oficiais do Brasil
regioes_brasil = ['Norte', 'Nordeste', 'Sudeste', 'Sul', 'Centro-Oeste']

# Filtro os registros estaduais para garantir a extração dos valores reais de cada região
# Utilizo as linhas dos estados (municipio nulo e estado preenchido)
df_estados_regiao = df[
    (df['regiao'].isin(regioes_brasil)) & 
    (df['estado'].notna()) & 
    (df['municipio'].isna())
].copy()

# Agrupo por região somando os casos novos registrados em 2025
df_pie = df_estados_regiao.groupby('regiao')['casosNovos'].sum().reset_index()

# Gero o gráfico de pizza interativo utilizando Plotly Express
fig_pie = px.pie(
    df_pie, 
    values='casosNovos', 
    names='regiao',
    title='Proporção de Casos Novos em 2025 por Região',
    color_discrete_sequence=px.colors.qualitative.Set2,
    hole=0.3
)

# Ajusto a exibição das porcentagens e rótulos no gráfico
fig_pie.update_traces(
    textinfo='percent+label',
    hoverinfo='label+value+percent'
)

# Renderizo o gráfico no Streamlit
st.plotly_chart(fig_pie, use_container_width=True)


"""
# 11. Subplots com Plotly: Crie subplots em Plotly que mostrem, lado a lado, gráficos de barras comparando os casos novos e os óbitos novos de COVID-19 por semana epidemiológica em duas diferentes regiões do Brasil. Explique as diferenças observadas entre as regiões.

A utilização de subplots permite comparar lado a lado o comportamento da pandemia em 
diferentes recortes geográficos, evidenciando particularidades regionais:

    Sincronismo das Ondas Epidemiológicas: Permite identificar se o surto de contágio 
    ocorreu de maneira simultânea nas duas regiões ou se houve defasagem temporal no 
    surgimento de novos picos.

    Proporcionalidade da Fatalidade: O acompanhamento concomitante de casos e óbitos 
    permite analisar a relação de letalidade e gravidade em cada região, destacando 
    possíveis disparidades no acesso a tratamento hospitalar e na capacidade de testagem.

A análise comparativa entre as regiões evidencia diferenças marcantes no volume e na 
dinâmica de contágio ao longo de 2025. O Sudeste apresenta picos mais frequentes e 
volumes absolutos elevados de casos novos ao longo de várias semanas, enquanto o Nordeste 
concentrou seu maior pico no início do ano (ultrapassando 15 mil casos) e manteve uma 
curva mais estabilizada nas semanas seguintes. Em ambas as regiões, o número de óbitos 
novos permanece em escala significativamente menor que o de casos, indicando uma baixa 
taxa de letalidade no período analisado.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Subplots com Plotly (Comparativo Sudeste vs. Nordeste)
# -----------------------------------------------------------------------------

st.header("Comparativo Semanal: Sudeste vs. Nordeste (Subplots Plotly)")

st.write(
    "A análise em subplots paralelos permite contrastar a evolução semanal de casos novos e óbitos novos "
    "entre as regiões Sudeste e Nordeste, evidenciando o ritmo de transmissão e o impacto de mortes em cada território."
)

# Defino as duas regiões escolhidas para o comparativo
regioes_comp = ['Sudeste', 'Nordeste']

# Filtro os registros estaduais das duas regiões (municipio nulo e estado preenchido)
df_sub = df[
    (df['regiao'].isin(regioes_comp)) & 
    (df['estado'].notna()) & 
    (df['municipio'].isna())
].copy()

# Agrupo por semana epidemiológica e região somando casos e óbitos novos
df_sub_semanal = df_sub.groupby(['semanaEpi', 'regiao'])[['casosNovos', 'obitosNovos']].sum().reset_index()

# Isolo os dados específicos de cada região
df_sudeste = df_sub_semanal[df_sub_semanal['regiao'] == 'Sudeste'].sort_values('semanaEpi')
df_nordeste = df_sub_semanal[df_sub_semanal['regiao'] == 'Nordeste'].sort_values('semanaEpi')

# Crio a estrutura de subplots com 1 linha e 2 colunas
fig_subplots = make_subplots(
    rows=1, cols=2, 
    subplot_titles=('Região Sudeste', 'Região Nordeste'),
    shared_yaxes=False
)

# Adiciono as barras de Casos Novos para o Sudeste (Coluna 1)
fig_subplots.add_trace(
    go.Bar(
        x=df_sudeste['semanaEpi'], 
        y=df_sudeste['casosNovos'], 
        name='Casos Novos (Sudeste)', 
        marker_color='#3498DB'
    ),
    row=1, col=1
)

# Adiciono as barras de Óbitos Novos para o Sudeste (Coluna 1)
fig_subplots.add_trace(
    go.Bar(
        x=df_sudeste['semanaEpi'], 
        y=df_sudeste['obitosNovos'], 
        name='Óbitos Novos (Sudeste)', 
        marker_color='#E74C3C'
    ),
    row=1, col=1
)

# Adiciono as barras de Casos Novos para o Nordeste (Coluna 2)
fig_subplots.add_trace(
    go.Bar(
        x=df_nordeste['semanaEpi'], 
        y=df_nordeste['casosNovos'], 
        name='Casos Novos (Nordeste)', 
        marker_color='#2ECC71'
    ),
    row=1, col=2
)

# Adiciono as barras de Óbitos Novos para o Nordeste (Coluna 2)
fig_subplots.add_trace(
    go.Bar(
        x=df_nordeste['semanaEpi'], 
        y=df_nordeste['obitosNovos'], 
        name='Óbitos Novos (Nordeste)', 
        marker_color='#E67E22'
    ),
    row=1, col=2
)

# Configuro o layout, títulos dos eixos e o modo de agrupamento das barras
fig_subplots.update_layout(
    title_text="Evolução de Casos e Óbitos por Semana Epidemiológica (2025)",
    barmode='group',
    height=500,
    hovermode="x unified"
)

fig_subplots.update_xaxes(title_text="Semana Epidemiológica", row=1, col=1)
fig_subplots.update_xaxes(title_text="Semana Epidemiológica", row=1, col=2)
fig_subplots.update_yaxes(title_text="Quantidade", row=1, col=1)

# Renderizo os subplots no Streamlit
st.plotly_chart(fig_subplots, use_container_width=True)


"""
# 12. Mapa Interativo com PyDeck: Utilize PyDeck para criar um mapa interativo que mostre a densidade populacional ajustada para os casos acumulados de COVID-19 por município em uma determinada região do Brasil. Explique como a densidade populacional pode influenciar a disseminação da COVID-19.

A densidade demográfica atua como um dos principais fatores determinantes no ritmo de 
propagação de vírus de transmissão respiratória:

    Frequência e Intensidade de Contatos Interpessoais: Áreas de alta densidade urbana 
    possuem maior concentração de pessoas por quilômetro quadrado, o que eleva a taxa 
    de contato social diário em espaços públicos, redes de transporte coletivo e 
    estabelecimentos comerciais.

    Velocidade de Circulação Viral: Em municípios densamente povoados, a probabilidade 
    de uma pessoa infectada cruzar com indivíduos suscetíveis é significativamente maior, 
    reduzindo o tempo de geração entre as cadeias de infecção e acelerando o surgimento 
    de novos picos.

    Ajuste Proporcional: Analisar a taxa de contágio ajustada pela população (ou seja, 
    incidência por milhão ou por cem mil habitantes) evita o viés de observar apenas 
    volumes absolutos, permitindo identificar o real impacto da taxa de transmissão 
    em municípios de pequeno, médio e grande porte.

"""

# -----------------------------------------------------------------------------
# EXERCÍCIO: Mapa Interativo 3D com PyDeck (Densidade/População na Região Sudeste)
# -----------------------------------------------------------------------------

st.header("Mapa Interativo 3D com PyDeck: Casos Ajustados pela População (Sudeste)")

st.write(
    "A densidade demográfica e o tamanho da população influenciam diretamente a velocidade de "
    "transmissão do vírus. Mapeio a seguir os principais municípios da Região Sudeste utilizando "
    "o PyDeck em visão 3D, onde a altura e a cor de cada coluna representam o volume total "
    "de casos registrados em 2025 ajustado pela população do município."
)

# Filtro os registros municipais da Região Sudeste (municipio preenchido)
df_sudeste_mun = df[
    (df['regiao'] == 'Sudeste') & 
    (df['municipio'].notna())
].copy()

# Agrupo por município somando os casos novos e obtendo o valor da população (TCU 2019)
df_pydeck_grp = df_sudeste_mun.groupby('municipio').agg({
    'casosNovos': 'sum',
    'populacaoTCU2019': 'first'
}).reset_index()

# Mapeio as coordenadas geográficas (latitude e longitude) dos principais polos da Região Sudeste
coordenadas_sudeste = {
    'São Paulo': {'lat': -23.5505, 'lon': -46.6333},
    'Campinas': {'lat': -22.9099, 'lon': -47.0626},
    'Guarulhos': {'lat': -23.4538, 'lon': -46.5333},
    'Rio de Janeiro': {'lat': -22.9068, 'lon': -43.1729},
    'Duque de Caxias': {'lat': -22.7856, 'lon': -43.3117},
    'Nova Iguaçu': {'lat': -22.7592, 'lon': -43.4511},
    'Belo Horizonte': {'lat': -19.9167, 'lon': -43.9345},
    'Uberlândia': {'lat': -18.9186, 'lon': -48.2772},
    'Juiz de Fora': {'lat': -21.7642, 'lon': -43.3496},
    'Vitória': {'lat': -20.3155, 'lon': -40.3128},
    'Vila Velha': {'lat': -20.3297, 'lon': -40.2925}
}

# Associo as coordenadas ao DataFrame
df_pydeck_grp['lat'] = df_pydeck_grp['municipio'].map(lambda m: coordenadas_sudeste.get(m, {}).get('lat'))
df_pydeck_grp['lon'] = df_pydeck_grp['municipio'].map(lambda m: coordenadas_sudeste.get(m, {}).get('lon'))

# Removo cidades sem coordenadas geográficas mapeadas
df_pydeck = df_pydeck_grp.dropna(subset=['lat', 'lon']).copy()

# Calculo a taxa de casos por 100.000 habitantes para ajustar o volume pela população
df_pydeck['casos_por_100k'] = (df_pydeck['casosNovos'] / df_pydeck['populacaoTCU2019']) * 100000
df_pydeck['casos_por_100k'] = df_pydeck['casos_por_100k'].fillna(0)

# Configuro a camada 3D (ColumnLayer) do PyDeck
camada_3d = pdk.Layer(
    "ColumnLayer",
    data=df_pydeck,
    get_position=["lon", "lat"],
    get_elevation="casos_por_100k",
    elevation_scale=100,
    radius=12000,
    get_fill_color="[255, 100 + (casos_por_100k / 10), 50, 180]",
    pickable=True,
    auto_highlight=True
)

# Defino a visão inicial da câmera apontada para a Região Sudeste
visao_inicial = pdk.ViewState(
    latitude=-22.0,
    longitude=-44.5,
    zoom=5.5,
    pitch=45,
    bearing=15
)

# Construo o mapa renderizável do PyDeck com tooltip explicativo
mapa_pydeck = pdk.Deck(
    layers=[camada_3d],
    initial_view_state=visao_inicial,
    tooltip={
        "html": "<b>Município:</b> {municipio}<br/>"
                "<b>Casos em 2025:</b> {casosNovos}<br/>"
                "<b>População:</b> {populacaoTCU2019}<br/>"
                "<b>Casos por 100k hab:</b> {casos_por_100k:.1f}",
        "style": {"backgroundColor": "steelblue", "color": "white"}
    }
)

# Exibo o mapa no Streamlit
st.pydeck_chart(mapa_pydeck)