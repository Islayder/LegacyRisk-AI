"""Análise estática sem executar o código recebido."""
import ast
import io
import tokenize
import zipfile
from pathlib import PurePosixPath
import networkx as nx
from radon.complexity import cc_visit

def read_zip(data):
    sources = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = [i for i in z.infolist() if not i.is_dir() and i.filename.endswith(".py") and "__MACOSX" not in i.filename]
        if len(entries) > 300 or sum(i.file_size for i in entries) > 3_000_000:
            raise ValueError("Limite: 300 arquivos Python e 3 MB descompactados.")
        for i in entries:
            p = PurePosixPath(i.filename)
            if p.is_absolute() or ".." in p.parts or i.filename in sources:
                raise ValueError("Caminho inválido ou duplicado.")
            raw = z.read(i)
            enc, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            sources[i.filename] = raw.decode(enc)
    if not sources:
        raise ValueError("Nenhum arquivo Python encontrado.")
    return sources

def is_test(path):
    p = PurePosixPath(path)
    return p.name.startswith("test_") or p.name.endswith("_test.py") or "tests" in p.parts

def analyze(sources):
    trees, errors = {}, {}
    for path, code in sorted(sources.items()):
        try:
            trees[path] = ast.parse(code)
        except SyntaxError as e:
            errors[path] = f"Linha {e.lineno}: {e.msg}"
    graph = nx.DiGraph()
    graph.add_nodes_from(trees)
    # Resolve imports por sufixo de caminho, somente se inequívocos.
    def resolve(name):
        suffix = name.replace(".", "/")
        matches = [p for p in trees if p == suffix+".py" or p.endswith("/"+suffix+".py") or p == suffix+"/__init__.py" or p.endswith("/"+suffix+"/__init__.py")]
        return matches[0] if len(matches) == 1 else None
    for path, tree in trees.items():
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module] if node.module else []
                names += [node.module+"."+a.name for a in node.names if node.module]
            elif isinstance(node, ast.ImportFrom) and node.level == 1:
                base = PurePosixPath(path).parent
                candidates = [str(base / ((node.module or a.name).replace(".", "/")+".py")) for a in node.names]
                for target in candidates:
                    if target in trees and target != path:
                        graph.add_edge(path, target)
            for name in names:
                target = resolve(name)
                if target and target != path:
                    graph.add_edge(path, target)
    production = graph.subgraph([p for p in graph if not is_test(p)]).copy()
    cycles = [sorted(c) for c in nx.strongly_connected_components(production) if len(c)>1]
    cyclic = set().union(*map(set, cycles)) if cycles else set()
    rows = []
    for path in production:
        blocks = cc_visit(sources[path])
        max_cc = max((b.complexity for b in blocks), default=1)
        complex_blocks = [{"name":b.name,"line":b.lineno,"cc":b.complexity} for b in blocks if b.complexity>=6]
        incoming = production.in_degree(path)
        outgoing = production.out_degree(path)
        impact = len(nx.ancestors(production,path))
        tests = sorted(p for p in graph.predecessors(path) if is_test(p))
        # Escalas heurísticas independentes, não probabilidades.
        permanence = min(100, 5*max(0,max_cc-1)+10*outgoing+25*(path in cyclic))
        intervention = min(100, 10*impact+5*incoming+25*(not tests)+20*(path in cyclic))
        rows.append(dict(module=path, max_cc=max_cc, complex_blocks=complex_blocks,
                         incoming=incoming,outgoing=outgoing,impact=impact,cycle=path in cyclic,
                         test_links=tests,permanence=permanence,intervention=intervention))
    rows.sort(key=lambda x:(-x["permanence"],-x["intervention"],x["module"]))
    return {"modules":rows,"edges":sorted([list(e) for e in production.edges]),"cycles":cycles,"parse_errors":errors}
