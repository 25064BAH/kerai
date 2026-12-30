"""Outils réels : calcul exact et contrôle de syntaxe. Rien n'est annoncé sans avoir été exécuté."""
import ast
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg}


def _value(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        result = node.value
    elif isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        result = OPS[type(node.op)](_value(node.operand))
    elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a, b = _value(node.left), _value(node.right)
        if isinstance(node.op, ast.Pow) and (abs(b) > 100 or abs(a) > 1e6):
            raise ValueError("trop grand")
        result = OPS[type(node.op)](a, b)
    else:
        raise ValueError("expression refusée")
    if isinstance(result, complex) or abs(result) > 1e100:
        raise ValueError("trop grand")
    return result


def calculate(question: str) -> list[str]:
    out = []
    # seulement des expressions avec espaces ou parenthèses, ou un * : évite les dates et les versions
    for raw in re.findall(r"(?<![\w./-])[\d(][\d\s.,+*/^()-]*[\d)](?![\w/-])", question.split("\n\n")[0])[:3]:
        if not re.search(r"\d\s*(\*|\^|\)|\s[+/-]\s|\+)\s*[\d(]", raw):
            continue
        try:
            value = _value(ast.parse(raw.replace(",", ".").replace("^", "**").strip(), mode="eval").body)
            out.append(f"{raw.strip()} = {round(value, 10):g}" if isinstance(value, float) else f"{raw.strip()} = {value}")
        except (SyntaxError, ValueError, ArithmeticError, RecursionError):
            pass
    return out


def check_python(answer: str) -> list[str]:
    results = []
    for i, code in enumerate(re.findall(r"```(?:python|py)\n([\s\S]*?)```", answer), 1):
        try:
            compile(code, "reponse", "exec")
            results.append(f"Bloc Python {i} : syntaxe valide (code non exécuté)")
        except (SyntaxError, ValueError) as exc:
            results.append(f"Bloc Python {i} : erreur de syntaxe ligne {getattr(exc, 'lineno', '?')}")
    return results
