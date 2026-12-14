"""Compile only the reviewed original helper definition; skip provider imports."""
import ast
from pathlib import Path
import random
import autopep8
ROOT=Path(__file__).resolve().parent

def load():
    source=ROOT/'upstream/generate_mutants.py';tree=ast.parse(source.read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='insert_comments_str']
    assert len(nodes)==1
    module=ast.Module(body=nodes,type_ignores=[])
    namespace=dict(ast=ast,random=random,autopep8=autopep8)
    exec(compile(module,str(source),'exec'),namespace)
    return namespace['insert_comments_str']
