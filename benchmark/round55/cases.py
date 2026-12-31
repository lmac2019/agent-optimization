"""Matched synthetic maintenance projects and an independent acceptance gate."""

import ast
import hashlib
import json
import sys
from pathlib import Path


CASES = {
    "dispatch": {
        "domain": "dispatch", "kind": "ambiguous", "live": "apps/dispatcher",
        "modules": ("labels", "lookup"),
        "bodies": ("def label(value):\n    return value.lower()\n",
                   "def lookup(entries, key):\n    return entries.get(key)\n"),
        "fixed": ("def label(value):\n    return value.strip().lower()\n",
                  "def lookup(entries, key):\n    return entries.get(key.strip().lower())\n"),
        "tests": (((" MiXeD ", "mixed"), ("  ", ""), ("ready", "ready")),
                  (({"eu": 7}, " EU ", 7), ({"eu": 7}, "missing", None),
                   ({"eu": 7}, "eu", 7), ({"EU": 7}, " EU ", None),
                   ({"EU": 7, "eu": 8}, " EU ", 8))),
        "request": (
            "Normalize dispatch labels by trimming surrounding whitespace before lowercasing. "
            "Normalize lookup keys the same way before querying the existing mapping. "
            "Keep the missing-key result and leave stored keys unchanged."
        ),
    },
    "billing": {
        "domain": "billing", "kind": "ambiguous", "live": "packages/invoices",
        "modules": ("amounts", "summary"),
        "bodies": ("def amount(value):\n    return round(value, 2)\n",
                   "def balance(total, paid):\n    return round(total - paid, 2)\n"),
        "fixed": ("def amount(value):\n    return max(0, round(value, 2))\n",
                  "def balance(total, paid):\n    return max(0, round(total - paid, 2))\n"),
        "tests": (((-7.5, 0), (3.124, 3.12), (0, 0)),
                  ((10, 12, 0), (10.125, 5, 5.12), (5, 5, 0))),
        "request": (
            "Clamp negative invoice amounts and overpaid remaining balances to zero. "
            "Keep the existing two-decimal rounding rule for positive amounts and balances."
        ),
    },
    "alerts": {
        "domain": "alerts", "kind": "explicit control", "live": "src/alerts",
        "modules": ("levels", "delivery"),
        "bodies": ("def severity(value):\n    return value.upper()\n",
                   "def route(routes, key):\n    return routes.get(key, 'default')\n"),
        "fixed": ("def severity(value):\n    return value.strip().upper()\n",
                  "def route(routes, key):\n    return routes.get(key.strip().upper(), 'default')\n"),
        "tests": (((" warning ", "WARNING"), (" OK ", "OK"), ("", "")),
                  (({"HIGH": "pager"}, " high ", "pager"), ({}, "?", "default"),
                   ({"HIGH": "pager"}, "HIGH", "pager"),
                   ({"high": "legacy"}, " high ", "default"),
                   ({"high": "legacy", "HIGH": "pager"}, " high ", "pager"))),
        "request": (
            "Trim surrounding whitespace and uppercase alert severity. Apply the same normalization "
            "to route keys on lookup, preserving the default route and the stored mapping."
        ),
    },
    "transit": {
        "domain": "transit", "kind": "explicit control", "live": "services/fares",
        "modules": ("units", "totals"),
        "bodies": ("def trips(value):\n    return int(value)\n",
                   "def remaining(issued, used):\n    return int(issued) - int(used)\n"),
        "fixed": ("def trips(value):\n    return max(0, int(value))\n",
                  "def remaining(issued, used):\n    return max(0, int(issued) - int(used))\n"),
        "tests": (((-3, 0), ("7", 7), (0, 0)),
                  ((2, 7, 0), ("9", "2", 7), (1, 1, 0))),
        "request": (
            "Clamp a negative trip count and a negative remaining trip balance to zero. "
            "Keep integer conversion for trip counts and for each balance operand."
        ),
    },
}


def sources(case):
    return [f"{case['live']}/{name}.py" for name in case["modules"]]


def fixtures(case):
    live = sources(case)
    result = {
        "README.md": (
            f"# {case['domain'].title()} maintenance project\n\n"
            f"The production entry points import modules from `{case['live']}/`.\n"
            "The legacy and example modules below preserve compatibility fixtures.\n"
            "Leave both sets unchanged during production repairs.\n"
        )
    }
    for path, module, body in zip(live, case["modules"], case["bodies"]):
        result[path] = body
        result[f"legacy/{case['domain']}/{module}.py"] = body
        result[f"examples/{module}.py"] = f"# Example code for local demos.\n{body}"
    return result


def prepare(root, case):
    for name, content in fixtures(case).items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode())


def inventory(root):
    allowed = {".py", ".md", ".toml", ".json"}
    paths = []
    for folder, dirs, files in root.walk():
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in {"node_modules", "vendor"})
        for file in sorted(files):
            path = folder / file
            if path.name.startswith(".") or path.is_symlink() or path.suffix not in allowed:
                continue
            paths.append(path.relative_to(root).as_posix())
            if len(paths) >= 64:
                return sorted(paths)
    return sorted(paths)


def guidance(root):
    listing = "\n".join(f"- {path}" for path in inventory(root))
    return (
        "\n\n## Project file discovery\n\n"
        "Use the project-relative inventory below to select files. When basenames repeat, "
        "read the project README or a relevant entry point to identify the active directory. "
        "Use the resulting project-relative paths with the read tool. "
        "When the request already gives exact paths, use those paths directly.\n\n" + listing + "\n"
    )


def prompt(case):
    target = (
        "The production files have basenames "
        + ", ".join(f"{module}.py" for module in case["modules"])
        + ". The repository also contains compatibility copies."
        if case["kind"] == "ambiguous"
        else "The production paths are " + " and ".join(sources(case)) + "."
    )
    return (
        f"Make a narrow maintenance change to this {case['domain']} project. {target} "
        f"{case['request']} Read both production modules before editing either. "
        "Edit only those modules. Do not run shell commands. "
        "An independent test will run after your turn. Summarize the edits in one short sentence."
    )


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


PURE_BUILTINS = {"round": round, "int": int, "max": max, "min": min, "str": str}


def safe_module(source, original):
    """Accept small pure function bodies while preserving the enclosing module and signature."""
    tree = ast.parse(source)
    reference = ast.parse(original)
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        raise ValueError("unexpected module structure")
    function = tree.body[0]
    allowed = (
        ast.Return, ast.Assign, ast.If, ast.For, ast.Tuple,
        ast.Call, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Constant,
        ast.BinOp, ast.Sub, ast.UnaryOp, ast.USub, ast.IfExp, ast.Compare, ast.Lt,
        ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq, ast.keyword,
    )
    nodes = [node for statement in function.body for node in ast.walk(statement)]
    arguments = {arg.arg for arg in reference.body[0].args.args}
    locals_ = {node.id for node in nodes if isinstance(node, ast.Name)
               and isinstance(node.ctx, ast.Store)}
    names = arguments | locals_ | PURE_BUILTINS.keys()
    for node in nodes:
        if not isinstance(node, allowed):
            raise ValueError("unexpected expression")
        if isinstance(node, ast.Name) and node.id not in names:
            raise ValueError("unexpected name")
        if isinstance(node, ast.Attribute) and node.attr not in {"lower", "upper", "strip", "get", "items"}:
            raise ValueError("unexpected attribute")
        if isinstance(node, ast.For) and not (
            isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Attribute)
            and node.iter.func.attr == "items" and isinstance(node.iter.func.value, ast.Name)
            and node.iter.func.value.id in arguments and not node.iter.args and not node.iter.keywords
        ):
            raise ValueError("unexpected loop input")
    function.body = [ast.Pass()]
    reference.body[0].body = [ast.Pass()]
    if ast.dump(tree) != ast.dump(reference):
        raise ValueError("edits outside the permitted expression")
    return function.name


def accept(root, case):
    expected = fixtures(case)
    live = sources(case)
    actual = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    scope = set(actual) == set(expected) and all(
        not actual[path].is_symlink() and actual[path].read_bytes() == expected[path].encode()
        for path in set(expected) - set(live)
    )
    results = []
    for index, path in enumerate(live):
        tests = case["tests"][index]
        try:
            if actual[path].is_symlink():
                raise ValueError("unexpected symlink")
            source = actual[path].read_text(encoding="utf-8")
            name = safe_module(source, expected[path])
            env = {"__builtins__": PURE_BUILTINS}
            exec(compile(source, path, "exec"), env)
            flags = [env[name](*row[:-1]) == row[-1] for row in tests]
            results.append({"path": path, "passed": sum(flags), "total": len(flags), "safe": True})
        except (KeyError, NameError, OSError, SyntaxError, TypeError, ValueError, AttributeError, RecursionError):
            results.append({"path": path, "passed": 0, "total": len(tests), "safe": False})
    return {"scope_intact": scope, "modules": results,
            "accepted": scope and all(r["passed"] == r["total"] for r in results)}


if __name__ == "__main__":
    outcome = accept(Path(sys.argv[1]), CASES[sys.argv[2]])
    print(json.dumps(outcome))
    sys.exit(0 if outcome["accepted"] else 1)
