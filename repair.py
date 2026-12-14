"""Use the same insertion sites while preserving original line identities."""
import ast,random

def positions(code,strength,seed):
    tree=ast.parse(code)
    lines=sorted({node.lineno for node in ast.walk(tree) if hasattr(node,'lineno')})
    random.Random(seed).shuffle(lines)
    return sorted(lines[:strength])

def insert_comments(code,line,strength,comments,seed):
    sites=positions(code,strength,seed)
    result=code.splitlines()
    for index,pos in reversed(list(enumerate(sites))):result.insert(pos-1,comments[index])
    return '\n'.join(result)+'\n',line+sum(pos<=line for pos in sites),sites
