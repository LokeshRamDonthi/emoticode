import ast
import subprocess
import tempfile
import os

def analyze_code(code: str) -> dict:
    issues = []
    score = 10.0

    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not ast.get_docstring(node):
                    issues.append(f"Function '{node.name}' has no docstring")
        complexity = sum(1 for _ in ast.walk(tree)
                         if isinstance(_, (ast.If, ast.For, ast.While, ast.Try)))
        if complexity > 10:
            issues.append(f"High cyclomatic complexity ({complexity})")
    except SyntaxError as e:
        issues.append(f"Syntax error: {e}")
        return {"score": 0, "issues": issues}

    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w") as f:
        f.write(code)
        tmp = f.name
    try:
        result = subprocess.run(
            ["pylint", tmp, "--output-format=text", "--score=yes"],
            capture_output=True, text=True
        )
        for line in result.stdout.splitlines():
            if ": " in line[:20]:
                msg = line.split(":")[-1].strip()
                if msg:
                    issues.append(msg)
            if "Your code has been rated at" in line:
                try:
                    score = float(line.split("at")[1].split("/")[0].strip())
                except Exception:
                    pass
    finally:
        os.unlink(tmp)

    return {"score": round(score, 1), "issues": issues[:8]}