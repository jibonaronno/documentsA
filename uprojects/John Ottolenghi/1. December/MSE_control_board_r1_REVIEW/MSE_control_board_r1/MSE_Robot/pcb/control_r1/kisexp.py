"""Minimal KiCad s-expression reader/writer that keeps track of which atoms were quoted."""
import re

TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


class Q(str):
    """A quoted string atom."""


def loads(text):
    stack, cur = [], []
    for t in TOK.findall(text):
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif t.startswith('"'):
            cur.append(Q(t[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            cur.append(t)
    return cur[0]


def _atom(a):
    if isinstance(a, Q):
        return '"' + a.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(a)


def dumps(node, indent=0):
    """Pretty-print; short leaf lists stay on one line."""
    pad = "\t" * indent
    if not isinstance(node, list):
        return pad + _atom(node)
    if all(not isinstance(x, list) for x in node):
        return pad + "(" + " ".join(_atom(x) for x in node) + ")"
    head = []
    i = 0
    while i < len(node) and not isinstance(node[i], list):
        head.append(_atom(node[i]))
        i += 1
    out = [pad + "(" + " ".join(head)]
    for x in node[i:]:
        out.append(dumps(x, indent + 1))
    out.append(pad + ")")
    return "\n".join(out)


def child(node, name):
    for x in node:
        if isinstance(x, list) and x and x[0] == name:
            return x
    return None


def children(node, name):
    return [x for x in node if isinstance(x, list) and x and x[0] == name]
