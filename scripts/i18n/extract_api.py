"""English/Hindi pairs written in the API's source, as JSON [[en, hi, where], ...]. Reads code, never runs it."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
out = []


def literal(node):
    try:
        return ast.literal_eval(node)
    except ValueError:
        return None


for file in sorted((ROOT / "src/Backend/app").rglob("*.py")):
    for node in ast.walk(ast.parse(file.read_text())):
        where = f"{file.relative_to(ROOT)}:{getattr(node, 'lineno', 0)}"
        if isinstance(node, ast.Dict):
            d = {k.value: v for k, v in zip(node.keys, node.values, strict=True) if isinstance(k, ast.Constant)}
            if "en" in d and "hi" in d:
                out.append([literal(d["en"]), literal(d["hi"]), where])
        elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "_s":  # crop_calendar stages
            out.append([literal(node.args[4]), literal(node.args[5]), where])
print(json.dumps([x for x in out if x[0] and x[1]], ensure_ascii=False))
