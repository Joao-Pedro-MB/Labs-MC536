# Lab07 - Modelo Lógico para Banco de Dados de Grafos

Estrutura de pastas:

~~~
├── README.md   <- arquivo apresentando a tarefa
├── lab07.drawio <- diagrama editável (draw.io)
└── images      <- arquivos de imagem usados na tarefa
~~~

# Aluno
* `218733`: `Joao Pedro de Moraes Bonucci`

## Modelo Lógico do Banco de Dados de Grafos

![Modelo Lógico de Grafos](images/lab07.png)

> **Notas de revisão sobre o diagrama (`lab07.drawio`):**
> * Há um erro de digitação no atributo `data_dascimento` em `paciente` (correto: `data_nascimento`).
> * Os campos textuais `cidade` em `unidade de saude` e `cidade`/`UF` em `residencia` replicam a hierarquia já modelada pelas arestas `(:Estado)-[:CONTEM]->(:Cidade)`. Em uma evolução do modelo, conectar `(:Cidade)-[:CONTEM]->(:Residencia)` elimina redundância e permite comparar a cidade de residência com a cidade da unidade de atendimento.

## Perguntas de Pesquisa/Análise

As três perguntas abaixo podem ser respondidas diretamente com consultas Cypher e métricas de análise de redes sobre o modelo lógico proposto:

### 1. Qual a cidade com mais casos?
* **Análise no grafo:** centralidade de grau (*in-degree* / contagem de caminhos) a partir de nós `:Cidade` até diagnósticos positivos, comparando tanto o volume absoluto quanto a taxa normalizada por `Cidade.populacao`.
* **Consulta Cypher:**

~~~cypher
MATCH (e:Estado)-[:CONTEM]->(c:Cidade)-[:CONTEM]->(:UnidadeSaude)-[:ATENDE]->(p:Paciente)-[:RECEBE]->(d:Diagnostico)
WHERE d.diagnostico = true
WITH e.nome AS estado, c.nome AS cidade, c.populacao AS populacao, COUNT(DISTINCT p) AS casos
RETURN estado,
       cidade,
       casos,
       round(100000.0 * casos / populacao, 2) AS casos_por_100k
ORDER BY casos DESC
LIMIT 10
~~~

### 2. Quais os sintomas mais frequentes?
* **Análise no grafo:** projeção do grafo bipartido `(:Paciente)-[:SENTE]->(:Sintoma)` filtrado por pacientes com diagnóstico positivo, ranqueando sintomas por grau de entrada (frequência) e severidade média.
* **Consulta Cypher:**

~~~cypher
MATCH (p:Paciente)-[:RECEBE]->(d:Diagnostico {diagnostico: true})
MATCH (p)-[:SENTE]->(s:Sintoma)
RETURN s.nome AS sintoma,
       COUNT(DISTINCT p) AS pacientes_afetados,
       round(AVG(s.severidade), 2) AS severidade_media
ORDER BY pacientes_afetados DESC
~~~

### 3. A probabilidade de infecção está relacionada com o local da residência?
* **Análise no grafo:** agrupamento por atributos espaciais do nó `:Residencia` (`zona`, `CEP`, `cidade`, `UF`) para estimar a taxa de positividade (`P(diagnostico = true | local)`) e detectar comunidades/clusters geográficos de maior risco.
* **Consulta Cypher:**

~~~cypher
MATCH (r:Residencia)<-[:MORA]-(p:Paciente)-[:RECEBE]->(d:Diagnostico)
WITH r.UF AS uf,
     r.cidade AS cidade,
     r.zona AS zona,
     COUNT(DISTINCT p) AS total_testados,
     COUNT(DISTINCT CASE WHEN d.diagnostico = true THEN p END) AS positivos
WHERE total_testados >= 10
RETURN uf,
       cidade,
       zona,
       total_testados,
       positivos,
       round(1.0 * positivos / total_testados, 4) AS taxa_infeccao
ORDER BY taxa_infeccao DESC
~~~
