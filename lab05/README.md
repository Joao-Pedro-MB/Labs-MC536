# Lab05 - Marcadores e Taxonomia em Cypher

Estrutura de pastas:

~~~
├── README.md  <- arquivo apresentando a tarefa
├── 1.png      <- captura original da execução no Neo4j Sandbox (subárvore)
└── 2.png      <- captura original da execução no Neo4j Sandbox (categoria direta)
~~~

# Aluno
* `218733`: `Joao Pedro de Moraes Bonucci`

## Carga Idempotente dos Dados (Neo4j 5 / Cypher)

> **Atualização (2026):** a carga original usava `CREATE`, o que duplicava nós e arestas quando executada mais de uma vez (como se vê nas capturas originais `1.png` e `2.png`), além de armazenar `acessos` como string. Usando `MERGE` e `toInteger(...)`, a carga passa a ser idempotente e tipada:

~~~cypher
LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/santanche/lab2learn/master/data/bookmarks/taxonomia.csv' AS line
MERGE (:Categoria {id: line.categoria});

LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/santanche/lab2learn/master/data/bookmarks/taxonomia.csv' AS line
WITH line WHERE line.superior IS NOT NULL AND line.superior <> ''
MATCH (cat:Categoria {id: line.categoria})
MATCH (sup:Categoria {id: line.superior})
MERGE (cat)-[:Superior]->(sup);

LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/santanche/lab2learn/master/data/bookmarks/marcadores.csv' AS line
MATCH (cat:Categoria {id: line.categoria})
MERGE (m:Marcador {titulo: line.titulo})
SET m.endereco = line.endereco,
    m.acessos  = toInteger(line.acessos)
MERGE (m)-[:Pertence]->(cat);
~~~

## Tarefa de Cypher sobre Marcadores e Taxonomia

### Tarefa 1

Escreva em Cypher uma consulta que retorne os marcadores da categoria `Serviços`, sem considerar as categorias subordinadas.

#### Resolução

> **Correção:** na versão de 2021, `MATCH(Marcador)-[:Pertence]->(Categoria{id: 'Serviços'})` omitia os dois-pontos (`:`), tratando `Marcador` e `Categoria` como nomes de variáveis em vez de rótulos (*labels*) de nós.

~~~cypher
MATCH (m:Marcador)-[:Pertence]->(c:Categoria {id: 'Serviços'})
RETURN m, c
ORDER BY m.titulo
~~~

Resultado esperado (2 marcadores diretos): `Correios` e `Yahoo`.

![Captura original da Tarefa 1 no Neo4j Sandbox (com nós duplicados por reexecução de CREATE)](2.png)

### Tarefa 2

Escreva em Cypher uma consulta que retorne os marcadores da categoria `Serviços`, considerando as categorias subordinadas.

#### Resolução

> **Correção:** a consulta de 2021 usava padrões diretamente dentro do `WHERE (...) OR (...)`, sintaxe descontinuada no Neo4j 4.x e **removida no Neo4j 5.x** (erro de sintaxe). Além disso, `MATCH (Marcador)` sem rótulo fazia varredura completa do grafo. O padrão de caminho de comprimento variável `*0..` resolve a categoria raiz (`0` saltos) e qualquer profundidade subordinada (`1..N` saltos) em uma única expressão compatível com Neo4j 4 e 5:

~~~cypher
MATCH (m:Marcador)-[:Pertence]->(:Categoria)-[:Superior*0..]->(:Categoria {id: 'Serviços'})
RETURN DISTINCT m
ORDER BY m.titulo
~~~

Forma alternativa explícita em Neo4j 5 usando `WHERE EXISTS { ... }`:

~~~cypher
MATCH (m:Marcador)
WHERE EXISTS {
  MATCH (m)-[:Pertence]->(:Categoria)-[:Superior*0..]->(:Categoria {id: 'Serviços'})
}
RETURN m
ORDER BY m.titulo
~~~

Resultado esperado (14 marcadores — idêntico à CTE recursiva do [Lab 04](../lab04/notebook/lab04-nhanes.ipynb)):
`Amazon`, `Americanas`, `Correios`, `Flipboard`, `Folha`, `G1`, `GMail`, `Google`, `Google News`, `Mercado Livre`, `Submarino`, `Terra`, `Yahoo`, `iBahia`.

![Captura original da Tarefa 2 no Neo4j Sandbox (execução de 2021 antes da deduplicação de carga)](1.png)
