"""A small semantic layer: metrics are declared in YAML and compiled to SQL.

No consumer writes metric SQL by hand. They call get_metric(), so a definition
changes in exactly one file and every surface moves together.
"""
import json
from datetime import date
from pathlib import Path

import duckdb
import yaml

HERE = Path(__file__).parent
TABLES = yaml.safe_load((HERE / "tables.yaml").read_text())
DIMS = yaml.safe_load((HERE / "dimensions.yaml").read_text())
METRICS = {k: v for k, v in yaml.safe_load((HERE / "metrics.yaml").read_text()).items()
           if not k.startswith("_")}


class SemanticError(ValueError):
    pass


def compile_metric(name, start, end, by=()):
    """Return the SQL for one metric, one period range and zero or more dimensions."""
    if name not in METRICS:
        raise SemanticError(f"unknown metric {name!r}; known: {sorted(METRICS)}")
    start, end = date.fromisoformat(str(start)), date.fromisoformat(str(end))   # a date and nothing else
    m = METRICS[name]
    table = TABLES[m["table"]]
    cols = [f"{table['period']} AS month"]
    for d in by:
        if d not in DIMS or m["table"] not in DIMS[d]["columns"]:
            raise SemanticError(f"{name} cannot be cut by {d!r}")
        cols.append(f"{DIMS[d]['columns'][m['table']]} AS {d}")
    where = [f"{table['partition']} BETWEEN DATE '{start}' AND DATE '{end}'"] + list(m.get("filters", []))
    keys = ", ".join(str(i + 1) for i in range(len(cols)))
    return (f"SELECT {', '.join(cols)}, {m['expr']} AS {name}\n"
            f"FROM {m['table']}\n"
            f"WHERE {' AND '.join(where)}\n"
            f"GROUP BY {keys}\nORDER BY {keys}")


def _walk(node, stop_at_select=False):
    """Yield every dict in a parsed query; optionally do not enter nested SELECTs."""
    if isinstance(node, dict):
        yield node
        for v in node.values():
            if not (stop_at_select and isinstance(v, dict) and v.get("type") == "SELECT_NODE"):
                yield from _walk(v, stop_at_select)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v, stop_at_select)


def _conditions(where):
    """Conditions that every row must meet: the parts of the WHERE clause joined by AND."""
    if where and where.get("type") == "CONJUNCTION_AND":
        for child in where["children"]:
            yield from _conditions(child)
    elif where:
        yield where


def _limits(condition, column):
    """True if the condition compares the column with a value, such as a date range."""
    if condition.get("class") == "BETWEEN":
        side = condition["input"]
    elif condition.get("type") in ("COMPARE_EQUAL", "COMPARE_GREATERTHAN", "COMPARE_GREATERTHANOREQUALTO"):
        side = condition["left"]
    else:
        return False
    return side.get("class") == "COLUMN_REF" and side["column_names"][-1].lower() == column


def check_sql(sql):
    """Guardrails for any SQL that goes through the layer. Returns a list of violations.

    The query is parsed, not searched as text, so quotes, comments and a second
    statement cannot hide anything. DuckDB's parser only accepts SELECT here.
    """
    with duckdb.connect() as parser:
        tree = json.loads(parser.execute("SELECT json_serialize_sql(?)", [sql]).fetchone()[0])
    if tree["error"]:
        return ["only a valid SELECT is allowed"]
    if len(tree["statements"]) != 1:
        return ["only one statement is allowed"]
    problems = []
    nodes = list(_walk(tree))
    if any((n.get("cte_map") or {}).get("map") for n in nodes):
        problems.append("WITH is not allowed, because its name could hide a real table")
    if any(n.get("class") == "STAR" for n in nodes):
        problems.append("SELECT * is not allowed")
    if any(n.get("type") == "TABLE_FUNCTION" for n in nodes):
        problems.append("functions that read files or systems are not allowed")
    for select in (n for n in nodes if n.get("type") == "SELECT_NODE"):
        for ref in _walk(select.get("from_table"), stop_at_select=True):
            if ref.get("type") != "BASE_TABLE":
                continue
            name = ref["table_name"]
            if name not in TABLES or ref.get("schema_name") or ref.get("catalog_name"):
                problems.append(f"table {name!r} is not in the registry")
            elif not any(_limits(c, TABLES[name]["partition"]) for c in _conditions(select.get("where_clause"))):
                problems.append(f"{name} needs a filter on its partition column {TABLES[name]['partition']}")
    return problems


def run_sql(con, sql):
    problems = check_sql(sql)
    if problems:
        raise SemanticError("; ".join(problems))
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def get_metric(con, name, start, end, by=()):
    return run_sql(con, compile_metric(name, start, end, by))


def total(con, name, start, end):
    """The total for a period. Additive metrics may be summed from parts;
    non-additive ones are always recomputed, never added up."""
    rows = get_metric(con, name, start, end)
    if METRICS[name]["additive"]:
        return sum(r[name] for r in rows)
    if len(rows) > 1:
        raise SemanticError(f"{name} is not additive: ask for one month at a time")
    return rows[0][name] if rows else 0
