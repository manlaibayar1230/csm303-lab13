"""Жижиг mutation testing хэрэгсэл (mutmut Windows дээр ажиллахгүй тул).

calc.py-д AST түвшинд нэг өөрчлөлт хийсэн мутант бүрийг үүсгэж, тест багц бүрийг ажиллуулна.
Мутант "алагдсан" = эх код дээр давсан ямар нэг тест мутант дээр унасан.
(Эх код дээр аль хэдийн унадаг тестүүдийг тооцохгүй — нуугдсан алдааг барьдаг тестүүд.)

Хэрэглээ:  python tools/mini_mutation.py tests_pynguin tests_hypothesis tests_ai1 tests_ai2
"""
import ast
import copy
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "calc.py").read_text(encoding="utf-8")

CMP_SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
            ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
BIN_SWAP = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Div: ast.Mult, ast.Mult: ast.Div}
BOOL_SWAP = {ast.And: ast.Or, ast.Or: ast.And}


def _targets(tree):
    """(тайлбар, мутаци хийх функц) жагсаалт буцаана."""
    out = []
    for i, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare):
            for j, op in enumerate(node.ops):
                if type(op) in CMP_SWAP:
                    out.append((i, ("cmp", j), f"L{node.lineno}: {type(op).__name__}->{CMP_SWAP[type(op)].__name__}"))
        elif isinstance(node, ast.BinOp) and type(node.op) in BIN_SWAP:
            out.append((i, ("bin",), f"L{node.lineno}: {type(node.op).__name__}->{BIN_SWAP[type(node.op)].__name__}"))
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOL_SWAP:
            out.append((i, ("bool",), f"L{node.lineno}: {type(node.op).__name__}->{BOOL_SWAP[type(node.op)].__name__}"))
        elif (isinstance(node, ast.Constant) and type(node.value) in (int, float)
              and getattr(node, "lineno", 0) > 20):
            step = 0.1 if isinstance(node.value, float) else 1
            for d in (+step, -step):
                out.append((i, ("const", d), f"L{node.lineno}: {node.value}->{round(node.value + d, 2)}"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append((i, ("not",), f"L{node.lineno}: drop 'not'"))
    return out


def _apply(tree, idx, kind):
    tree = copy.deepcopy(tree)
    node = list(ast.walk(tree))[idx]
    parent_map = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    if kind[0] == "cmp":
        node.ops[kind[1]] = CMP_SWAP[type(node.ops[kind[1]])]()
    elif kind[0] == "bin":
        node.op = BIN_SWAP[type(node.op)]()
    elif kind[0] == "bool":
        node.op = BOOL_SWAP[type(node.op)]()
    elif kind[0] == "const":
        node.value = round(node.value + kind[1], 2) if isinstance(node.value, float) else node.value + kind[1]
    elif kind[0] == "not":
        parent = parent_map[node]
        for field, val in ast.iter_fields(parent):
            if val is node:
                setattr(parent, field, node.operand)
    return ast.unparse(ast.fix_missing_locations(tree))


def _failed(suite, src):
    """src-тэй calc.py дээр suite-ийг ажиллуулж, унасан тестийн ID олонлог буцаана."""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "calc.py").write_text(src, encoding="utf-8")
        xml = Path(d) / "r.xml"
        env = dict(os.environ, PYTHONPATH=d, PYTHONIOENCODING="utf-8")
        subprocess.run(
            [sys.executable, "-m", "pytest", str(ROOT / suite), "-q", "-p", "no:cacheprovider",
             "--hypothesis-seed=0", f"--junitxml={xml}", "--rootdir", d],
            cwd=d, env=env, capture_output=True, timeout=600)
        failed = set()
        for tc in ET.parse(xml).getroot().iter("testcase"):
            if tc.find("failure") is not None or tc.find("error") is not None:
                failed.add(tc.get("classname") + "::" + tc.get("name"))
        return failed


def main(suites):
    tree = ast.parse(SRC)
    mutants = [(desc, _apply(tree, i, k)) for i, k, desc in _targets(tree)]
    report = {}
    for suite in suites:
        base = _failed(suite, SRC)
        survived = []
        for desc, msrc in mutants:
            if not (_failed(suite, msrc) - base):
                survived.append(desc)
        killed = len(mutants) - len(survived)
        report[suite] = {"mutants": len(mutants), "killed": killed,
                         "score": round(100 * killed / len(mutants), 1), "survived": survived}
        print(f"{suite:20s} {killed}/{len(mutants)} = {report[suite]['score']}%", flush=True)
        for s in survived:
            print("    survived:", s, flush=True)
    (ROOT / "tools" / "mutation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or ["tests_pynguin", "tests_hypothesis", "tests_ai1", "tests_ai2", "tests_ai3_haiku"])
