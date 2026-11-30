import ast

from app.graphs.state import CodeExplainerState


def analyze_python_code(state: CodeExplainerState) -> dict:
    code = state["code"]
    language = state["language"]

    # AST analysis is currently supported only for Python
    if language.lower() != "python":
        return {
            "ast_analysis": {
                "supported": False,
                "message": "AST analysis is currently supported only for Python.",
            }
        }

    try:
        tree = ast.parse(code)

        functions = []
        classes = []
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)

            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)

            elif isinstance(node, ast.Import):
                for name in node.names:
                    imports.append(name.name)

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)

        analysis = {
            "supported": True,
            "functions": functions,
            "classes": classes,
            "imports": imports,
            "function_count": len(functions),
            "class_count": len(classes),
        }

        return {"ast_analysis": analysis}

    except SyntaxError as error:
        return {
            "ast_analysis": {
                "supported": True,
                "error": f"Syntax error: {error.msg}",
                "line": error.lineno,
            }
        }
