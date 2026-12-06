# Aluno
* João Pedro de Moraes Bonucci

# Laboratórios
* [Laboratório 1 - API de Acesso a Dados](lab01/)
* [Laboratório 2 - Modelos Lógicos através de API de Acesso](lab02/)
* [Laboratório 3 - SQL no NHANES](lab03/)
* [Laboratório 4 - SQL Avançado (NHANES e Taxonomia)](lab04/)
* [Laboratório 5 - Marcadores e Taxonomia em Cypher](lab05/)
* [Laboratório 6 - Artigo de Dataset Público](lab06/)
* [Laboratório 7 - Modelo Lógico para Banco de Dados de Grafos](lab07/)
* [Laboratório 9 - Grafo de Conhecimento](lab09/)

*(O Laboratório 8 correspondeu à etapa em equipe, entregue no repositório do projeto.)*

# Estrutura de Arquivos e Pastas

~~~
├── README.md   <- apresentação do aluno
├── data/nhanes <- CSVs do NHANES 2013-2014 compartilhados pelos labs 3 e 4
├── lab01       <- primeiro lab (APIs JSON, CSV, XML e engenharia reversa)
├── lab02       <- segundo lab (DBPedia, MeSH e OpenStreetMap)
├── lab03       <- terceiro lab (SQL básico no NHANES com DuckDB)
├── lab04       <- quarto lab (SQL avançado e hierarquias com CTE recursiva)
├── lab05       <- quinto lab (Cypher sobre Marcadores e Taxonomia)
├── lab06       <- sexto lab (análise do artigo EventNarrative)
├── lab07       <- sétimo lab (modelo lógico de grafos)
├── lab09       <- nono lab (grafo de conhecimento em RDF/Turtle e SPARQL)
└── tests       <- testes automatizados dos notebooks, SQL, grafos e SPARQL
~~~

# Execução

~~~bash
uv sync --dev
uv run jupyter lab
uv run pytest
~~~
