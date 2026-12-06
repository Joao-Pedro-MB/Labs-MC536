# Lab09 - Grafo de Conhecimento

Estrutura de pastas:

~~~
├── README.md  <- arquivo apresentando a tarefa
│
└── images     <- arquivos de imagem usados na tarefa
~~~

# Aluno
* `218733`: `Joao Pedro de Moraes Bonucci`

## Modelo de Grafo de Conhecimento — Publicação e Enriquecimento

![Modelo de Grafo de Conhecimento](images/graph.png)

> **Notas sobre o modelo de classes (`images/graph.png`):**
> * A aresta entre `Endereço` e `Paciente` (sem rótulo na imagem original) representa a relação `:resideEm` (no sentido `Paciente -> Endereço`, ou inversa `:possuiMorador` no sentido `Endereço -> Paciente`).
> * Para publicação e enriquecimento como **Linked Data** no modelo RDF `(recurso, propriedade, valor)`, vinculamos `:Cidade` aos identificadores do **Wikidata** (`owl:sameAs`) e `:Sintoma` aos descritores médicos do **MeSH** (`skos:exactMatch`), permitindo cruzar dados epidemiológicos locais com população, coordenadas e sinônimos clínicos.

## Exemplo de Instâncias em RDF (Turtle)

O grafo abaixo concretiza o modelo de classes acima no formato `(sujeito, predicado, objeto)` com 7 pacientes, 2 cidades (`Campinas` e `São Paulo`), laudos diagnósticos, sintomas ligados ao MeSH e relações de contato:

~~~turtle
@prefix :     <http://mc536.unicamp.br/covid#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix wd:   <http://www.wikidata.org/entity/> .
@prefix mesh: <http://id.nlm.nih.gov/mesh/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

# Hierarquia geográfica enriquecida com Wikidata
:Estado_SP a :Estado ;
    rdfs:label "São Paulo" ;
    owl:sameAs wd:Q175 ;
    :possuiCidade :Cidade_Campinas, :Cidade_SaoPaulo .

:Cidade_Campinas a :Cidade ;
    rdfs:label "Campinas" ;
    owl:sameAs wd:Q171617 ;
    :possuiEndereco :End_BaraoGeraldo, :End_Cambui .

:Cidade_SaoPaulo a :Cidade ;
    rdfs:label "São Paulo" ;
    owl:sameAs wd:Q174 ;
    :possuiEndereco :End_Pinheiros .

:End_BaraoGeraldo a :Endereco ; :cep "13083-852" .
:End_Cambui        a :Endereco ; :cep "13025-001" .
:End_Pinheiros     a :Endereco ; :cep "05422-001" .

# Sintomas enriquecidos com descritores MeSH
:Sintoma_Febre a :Sintoma ;
    rdfs:label "Febre" ;
    skos:exactMatch mesh:D005334 .

:Sintoma_Tosse a :Sintoma ;
    rdfs:label "Tosse" ;
    skos:exactMatch mesh:D003371 .

:Sintoma_Anosmia a :Sintoma ;
    rdfs:label "Anosmia" ;
    skos:exactMatch mesh:D000843 .

:Sintoma_Dispneia a :Sintoma ;
    rdfs:label "Dispneia" ;
    skos:exactMatch mesh:D004417 .

# Pacientes, laudos, sintomas e rede de contato
:P1 a :Paciente ;
    :resideEm :End_BaraoGeraldo ;
    :possuiLaudo :L1 ;
    :sente :Sintoma_Febre, :Sintoma_Tosse, :Sintoma_Anosmia .
:L1 a :Laudo ; :positivo true ; :data "2021-10-01"^^xsd:date .

:P2 a :Paciente ;
    :resideEm :End_BaraoGeraldo ;
    :teveContato :P1 ;
    :possuiLaudo :L2 ;
    :sente :Sintoma_Febre, :Sintoma_Tosse .
:L2 a :Laudo ; :positivo true ; :data "2021-10-04"^^xsd:date .

:P3 a :Paciente ;
    :resideEm :End_Cambui ;
    :teveContato :P1 ;
    :possuiLaudo :L3 ;
    :sente :Sintoma_Febre, :Sintoma_Dispneia .
:L3 a :Laudo ; :positivo true ; :data "2021-10-05"^^xsd:date .

:P4 a :Paciente ;
    :resideEm :End_Cambui ;
    :teveContato :P1 ;
    :possuiLaudo :L4 .
:L4 a :Laudo ; :positivo false ; :data "2021-10-06"^^xsd:date .

:P5 a :Paciente ;
    :resideEm :End_Pinheiros ;
    :possuiLaudo :L5 ;
    :sente :Sintoma_Tosse, :Sintoma_Anosmia .
:L5 a :Laudo ; :positivo true ; :data "2021-10-07"^^xsd:date .

:P6 a :Paciente ;
    :resideEm :End_Pinheiros ;
    :possuiLaudo :L6 .
:L6 a :Laudo ; :positivo false ; :data "2021-10-08"^^xsd:date .

:P7 a :Paciente ;
    :resideEm :End_Cambui ;
    :possuiLaudo :L7 .
:L7 a :Laudo ; :positivo false ; :data "2021-10-09"^^xsd:date .
~~~

## Perguntas de Pesquisa e Queries SPARQL

As três consultas SPARQL 1.1 abaixo respondem às perguntas de pesquisa sobre o grafo RDF acima (e são validadas automaticamente via `rdflib` em `tests/test_labs.py`):

### 1. Qual a cidade com mais casos?

~~~sparql
PREFIX :     <http://mc536.unicamp.br/covid#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?cidadeNome (COUNT(DISTINCT ?p) AS ?casos)
WHERE {
  ?cidade a :Cidade ;
          rdfs:label ?cidadeNome ;
          :possuiEndereco ?end .
  ?p a :Paciente ;
     :resideEm ?end ;
     :possuiLaudo ?laudo .
  ?laudo :positivo true .
}
GROUP BY ?cidadeNome
ORDER BY DESC(?casos) ?cidadeNome
~~~

### 2. Quais os sintomas mais frequentes?

~~~sparql
PREFIX :     <http://mc536.unicamp.br/covid#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?sintomaNome ?meshUri (COUNT(DISTINCT ?p) AS ?frequencia)
WHERE {
  ?p a :Paciente ;
     :possuiLaudo ?laudo ;
     :sente ?sintoma .
  ?laudo :positivo true .
  ?sintoma rdfs:label ?sintomaNome ;
           skos:exactMatch ?meshUri .
}
GROUP BY ?sintomaNome ?meshUri
ORDER BY DESC(?frequencia) ?sintomaNome
~~~

### 3. Qual a probabilidade de infecção com contato?

Compara a proporção de laudos positivos entre pacientes que tiveram contato registrado (`:teveContato`) com um caso confirmado e pacientes sem contato registrado:

~~~sparql
PREFIX :   <http://mc536.unicamp.br/covid#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?grupo
       (COUNT(DISTINCT ?p) AS ?total)
       (COUNT(DISTINCT ?pPos) AS ?infectados)
       (xsd:decimal(COUNT(DISTINCT ?pPos)) / xsd:decimal(COUNT(DISTINCT ?p)) AS ?probabilidade)
WHERE {
  ?p a :Paciente ;
     :possuiLaudo ?laudo .
  BIND(
    IF(
      EXISTS { ?p :teveContato ?outro . ?outro :possuiLaudo/:positivo true },
      "Com contato",
      "Sem contato"
    ) AS ?grupo
  )
  OPTIONAL {
    ?p :possuiLaudo ?laudoPos .
    ?laudoPos :positivo true .
    BIND(?p AS ?pPos)
  }
}
GROUP BY ?grupo
ORDER BY ?grupo
~~~
