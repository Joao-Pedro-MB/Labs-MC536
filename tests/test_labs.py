"""Automated offline verification for all Labs-MC536 notebooks, SQL, graphs, RDF/SPARQL, and links."""

from __future__ import annotations

import re
from pathlib import Path

import duckdb
import nbformat
import networkx as nx
import pytest
from rdflib import Graph

REPO = Path(__file__).resolve().parent.parent

NOTEBOOKS = [
    REPO / "lab01/notebook/lab01.ipynb",
    REPO / "lab02/notebook/lab2-logic-model-dbpedia.ipynb",
    REPO / "lab02/notebook/modelo.ipynb",
    REPO / "lab03/notebook/lab03-nhanes.ipynb",
    REPO / "lab04/notebook/lab04-nhanes.ipynb",
]

READMES = [
    REPO / "README.md",
    REPO / "lab01/README.md",
    REPO / "lab02/README.md",
    REPO / "lab03/README.md",
    REPO / "lab04/README.md",
    REPO / "lab05/README.md",
    REPO / "lab06/README.md",
    REPO / "lab07/README.md",
    REPO / "lab09/README.md",
]

TAXONOMIA_EDGES = [
    ("Serviços", "Geral"),
    ("Acadêmico", "Geral"),
    ("Relacionamento", "Geral"),
    ("Busca", "Serviços"),
    ("Portal", "Serviços"),
    ("Mail", "Serviços"),
    ("Vendas", "Serviços"),
    ("Universidade", "Acadêmico"),
    ("CG", "Acadêmico"),
    ("Sociedade", "Acadêmico"),
    ("Rede Social", "Relacionamento"),
    ("Marketplace", "Vendas"),
    ("Loja", "Vendas"),
    ("Notícias", "Portal"),
    ("Agregador", "Portal"),
]

MARCADORES = [
    ("Terra", "http://www.terra.com.br", 295, "Portal"),
    ("POVRay", "http://www.povray.org", 2, "CG"),
    ("SBC", "http://www.sbc.org.br", 26, "Sociedade"),
    ("Correios", "http://www.correios.com.br", 45, "Serviços"),
    ("GMail", "http://www.gmail.com", 296, "Mail"),
    ("Google", "http://www.google.com", 1590, "Busca"),
    ("Yahoo", "http://www.yahoo.com", 134, "Serviços"),
    ("Orkut", "http://www.orkut.com", 45, "Rede Social"),
    ("iBahia", "http://www.ibahia.com", 3, "Portal"),
    ("Submarino", "http://www.submarino.com.br", 320, "Loja"),
    ("Amazon", "https://www.amazon.com.br", 410, "Marketplace"),
    ("Americanas", "https://www.americanas.com.br", 320, "Loja"),
    ("Mercado Livre", "https://www.mercadolivre.com.br", 500, "Marketplace"),
    ("G1", "https://g1.globo.com", 1200, "Notícias"),
    ("Folha", "https://www.folha.uol.com.br", 850, "Notícias"),
    ("Google News", "https://news.google.com", 900, "Agregador"),
    ("Flipboard", "https://flipboard.com", 950, "Agregador"),
]

EXPECTED_SERVICOS_SUBTREE = [
    "Amazon",
    "Americanas",
    "Correios",
    "Flipboard",
    "Folha",
    "G1",
    "GMail",
    "Google",
    "Google News",
    "Mercado Livre",
    "Submarino",
    "Terra",
    "Yahoo",
    "iBahia",
]


@pytest.mark.parametrize("nb_path", NOTEBOOKS, ids=lambda p: p.relative_to(REPO).as_posix())
def test_notebook_valid_and_executed_without_errors(nb_path: Path) -> None:
    nb = nbformat.read(nb_path, as_version=4)
    nbformat.validate(nb)

    code_cells = [c for c in nb.cells if c.cell_type == "code" and c.source.strip()]
    assert code_cells, f"{nb_path} has no code cells"

    for idx, cell in enumerate(code_cells):
        assert cell.get("execution_count") is not None, (
            f"{nb_path.name} code cell #{idx} was not executed"
        )
        errors = [o for o in cell.get("outputs", []) if o.get("output_type") == "error"]
        assert not errors, f"{nb_path.name} code cell #{idx} has error output: {errors}"


@pytest.mark.parametrize("md_path", READMES, ids=lambda p: p.relative_to(REPO).as_posix())
def test_markdown_local_links_resolve(md_path: Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    # Remove fenced code blocks before scanning Markdown links
    text_no_code = re.sub(r"(?:```|~~~).*?(?:```|~~~)", "", text, flags=re.DOTALL)
    links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text_no_code)
    for target in links:
        target = target.strip().split()[0]
        if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        resolved = (md_path.parent / target.split("#", 1)[0]).resolve()
        assert resolved.exists(), f"Broken link in {md_path.relative_to(REPO)}: {target}"


def test_nhanes_and_taxonomia_sql_invariants() -> None:
    data_dir = REPO / "data/nhanes"
    con = duckdb.connect()
    con.execute(
        f"""
        CREATE TABLE Person (
            Id INTEGER PRIMARY KEY,
            Gender INTEGER,
            Age INTEGER
        );
        INSERT INTO Person
            SELECT id, gender, age FROM read_csv('{data_dir}/demographic-person.csv');

        CREATE TABLE Drug (
            Code VARCHAR(6) PRIMARY KEY,
            Name VARCHAR(100) NOT NULL
        );
        INSERT INTO Drug
            SELECT code, name FROM read_csv('{data_dir}/medications-drug.csv');

        CREATE TABLE DrugUse (
            PersonId INTEGER NOT NULL REFERENCES Person(Id),
            DrugCode VARCHAR(6) NOT NULL REFERENCES Drug(Code),
            DaysUse INTEGER
        );
        INSERT INTO DrugUse
            SELECT person_id, drug_code, days_use FROM read_csv('{data_dir}/medications-use.csv');
        """
    )

    counts = con.sql(
        """
        SELECT (SELECT COUNT(*) FROM Person),
               (SELECT COUNT(DISTINCT PersonId) FROM DrugUse),
               (SELECT COUNT(*) FROM Drug),
               (SELECT COUNT(*) FROM (
                   SELECT PersonId, DrugCode FROM DrugUse
                   GROUP BY PersonId, DrugCode HAVING COUNT(*) > 1
               ))
        """
    ).fetchall()[0]
    assert counts == (10175, 4033, 696, 68)

    # Top drug (Lab 04 Q2-Q4)
    top_drug = con.sql(
        """
        SELECT D.Code, D.Name, COUNT(DISTINCT DU.PersonId) AS n
        FROM Drug D
        LEFT JOIN DrugUse DU ON DU.DrugCode = D.Code
        GROUP BY D.Code, D.Name
        ORDER BY n DESC, D.Code
        LIMIT 1
        """
    ).fetchall()[0]
    assert top_drug[0] == "d00732"
    assert top_drug[1] == "LISINOPRIL"

    # Population mean vs user-only mean (Lab 04 Q5) and 80+ age mean (Lab 04 Q7)
    means = con.sql(
        """
        WITH PerPerson AS (
            SELECT P.Id, P.Age, COUNT(DISTINCT DU.DrugCode) AS NDrugs
            FROM Person P
            LEFT JOIN DrugUse DU ON DU.PersonId = P.Id
            GROUP BY P.Id, P.Age
        )
        SELECT ROUND(AVG(NDrugs), 4),
               ROUND(AVG(NDrugs) FILTER (WHERE NDrugs > 0), 4),
               ROUND(AVG(NDrugs) FILTER (WHERE Age >= 80), 4)
        FROM PerPerson
        """
    ).fetchall()[0]
    assert means == (1.3708, 3.4585, 4.8352)

    # Recursive CTE for Lab 04 Hierarquias Tarefa 2
    con.execute(
        """
        CREATE TABLE Taxonomia (
            Categoria VARCHAR(50) PRIMARY KEY,
            Superior VARCHAR(50) REFERENCES Taxonomia(Categoria)
        );
        CREATE TABLE Marcadores (
            Titulo VARCHAR(50) PRIMARY KEY,
            Endereco VARCHAR(80) NOT NULL,
            Acessos INTEGER,
            Categoria VARCHAR(50) NOT NULL REFERENCES Taxonomia(Categoria)
        );
        """
    )
    con.execute("INSERT INTO Taxonomia VALUES ('Geral', NULL)")
    con.executemany("INSERT INTO Taxonomia VALUES (?, ?)", TAXONOMIA_EDGES)
    con.executemany("INSERT INTO Marcadores VALUES (?, ?, ?, ?)", MARCADORES)

    subtree = [
        row[0]
        for row in con.sql(
            """
            WITH RECURSIVE Subcategorias(Categoria) AS (
                SELECT Categoria FROM Taxonomia WHERE Categoria = 'Serviços'
              UNION
                SELECT T.Categoria
                FROM Taxonomia T
                JOIN Subcategorias S ON T.Superior = S.Categoria
            )
            SELECT M.Titulo
            FROM Marcadores M
            JOIN Subcategorias S ON M.Categoria = S.Categoria
            ORDER BY M.Titulo
            """
        ).fetchall()
    ]
    assert subtree == EXPECTED_SERVICOS_SUBTREE


def test_lab05_cypher_graph_semantics() -> None:
    g = nx.DiGraph()
    g.add_node("Geral", label="Categoria")
    for child, parent in TAXONOMIA_EDGES:
        g.add_node(child, label="Categoria")
        g.add_node(parent, label="Categoria")
        g.add_edge(child, parent, rel="Superior")

    for titulo, endereco, acessos, cat in MARCADORES:
        g.add_node(titulo, label="Marcador", endereco=endereco, acessos=acessos)
        g.add_edge(titulo, cat, rel="Pertence")

    # Tarefa 1: direct bookmarks in Serviços
    direct = sorted(
        m
        for m, data in g.nodes(data=True)
        if data.get("label") == "Marcador" and g.has_edge(m, "Serviços")
    )
    assert direct == ["Correios", "Yahoo"]

    # Tarefa 2: Serviços + all subordinate categories (:Superior*0..)
    allowed_categories = {"Serviços"} | nx.ancestors(g, "Serviços")
    subtree = sorted(
        m
        for m, data in g.nodes(data=True)
        if data.get("label") == "Marcador"
        and any(target in allowed_categories for target in g.successors(m))
    )
    assert subtree == EXPECTED_SERVICOS_SUBTREE


def test_lab09_rdf_turtle_and_sparql_queries() -> None:
    readme = (REPO / "lab09/README.md").read_text(encoding="utf-8")

    turtle_blocks = re.findall(r"~~~turtle\s*\n(.*?)~~~", readme, flags=re.DOTALL)
    sparql_blocks = re.findall(r"~~~sparql\s*\n(.*?)~~~", readme, flags=re.DOTALL)

    assert len(turtle_blocks) == 1, "Expected 1 Turtle RDF block in lab09/README.md"
    assert len(sparql_blocks) == 3, "Expected 3 SPARQL query blocks in lab09/README.md"

    graph = Graph()
    graph.parse(data=turtle_blocks[0], format="turtle")
    assert len(graph) > 20

    # Query 1: Cidade com mais casos
    q1_rows = [(str(row[0]), int(row[1])) for row in graph.query(sparql_blocks[0])]
    assert q1_rows == [("Campinas", 3), ("São Paulo", 1)]

    # Query 2: Sintomas mais frequentes entre casos positivos
    q2_rows = [(str(row[0]), str(row[1]), int(row[2])) for row in graph.query(sparql_blocks[1])]
    assert q2_rows[0][0] == "Febre"
    assert q2_rows[0][1] == "http://id.nlm.nih.gov/mesh/D005334"
    assert q2_rows[0][2] == 3
    assert len(q2_rows) == 4

    # Query 3: Probabilidade de infecção com contato vs. sem contato
    q3_rows = {
        str(row[0]): (int(row[1]), int(row[2]), float(row[3]))
        for row in graph.query(sparql_blocks[2])
    }
    assert set(q3_rows.keys()) == {"Com contato", "Sem contato"}
    assert q3_rows["Com contato"][:2] == (3, 2)
    assert q3_rows["Sem contato"][:2] == (4, 2)
    assert q3_rows["Com contato"][2] == pytest.approx(2 / 3, rel=1e-4)
    assert q3_rows["Sem contato"][2] == pytest.approx(0.5, rel=1e-4)
