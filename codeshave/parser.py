"""
AST-based code compression, symbol extraction, and surgical symbol retrieval.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import Optional, Tuple

_LINE_MARKER_PREFIX = "__CODESHAVE_LINE_"
_LINE_MARKER_SUFFIX = "__"


@dataclass
class SymbolInfo:
    name: str
    kind: str  # 'class', 'function', 'async_function', 'variable'
    line_number: int
    end_line_number: int = 0
    docstring: Optional[str] = None
    parameters: list[str] = field(default_factory=list)
    return_type: Optional[str] = None


class SkeletonTransformer(ast.NodeTransformer):
    """
    Transforms a Python Abstract Syntax Tree (AST) into a structural skeleton.
    Strips executable implementation bodies while preserving:
      - Function/method signatures, parameter type annotations, and default values
      - Return type annotations
      - Decorators
      - Class hierarchies, base classes, and class-level type annotations
      - Module-level constants, type aliases, and public exports (__all__)
      - Docstrings (optional)
      - Original line-range markers [Lstart-Lend] (optional)
    """

    def __init__(
        self,
        preserve_docstrings: bool = True,
        preserve_private: bool = True,
        include_line_numbers: bool = False,
    ):
        self.preserve_docstrings = preserve_docstrings
        self.preserve_private = preserve_private
        self.include_line_numbers = include_line_numbers
        self.line_markers: dict[str, str] = {}
        self._marker_counter = 0

    def _create_ellipsis_body(
        self,
        docstring: Optional[str],
        lineno: Optional[int] = None,
        end_lineno: Optional[int] = None,
    ) -> list[ast.stmt]:
        body: list[ast.stmt] = []
        if self.preserve_docstrings and docstring:
            body.append(ast.Expr(value=ast.Constant(value=docstring)))

        if self.include_line_numbers and lineno and end_lineno:
            self._marker_counter += 1
            token = f"{_LINE_MARKER_PREFIX}{self._marker_counter}{_LINE_MARKER_SUFFIX}"
            self.line_markers[token] = f"[L{lineno}-L{end_lineno}]"
            # Placeholder statement replaced cleanly after ast.unparse()
            body.append(ast.Expr(value=ast.Name(id=token, ctx=ast.Load())))
        else:
            body.append(ast.Expr(value=ast.Constant(value=Ellipsis)))
        return body

    def visit_FunctionDef(self, node: ast.FunctionDef) -> Optional[ast.FunctionDef]:
        if not self.preserve_private and node.name.startswith("_") and not node.name.startswith("__"):
            return None
        docstring = ast.get_docstring(node)
        start_ln = node.lineno
        end_ln = getattr(node, "end_lineno", start_ln)
        node.body = self._create_ellipsis_body(docstring, start_ln, end_ln)
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> Optional[ast.AsyncFunctionDef]:
        if not self.preserve_private and node.name.startswith("_") and not node.name.startswith("__"):
            return None
        docstring = ast.get_docstring(node)
        start_ln = node.lineno
        end_ln = getattr(node, "end_lineno", start_ln)
        node.body = self._create_ellipsis_body(docstring, start_ln, end_ln)
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> Optional[ast.ClassDef]:
        if not self.preserve_private and node.name.startswith("_") and not node.name.startswith("__"):
            return None

        docstring = ast.get_docstring(node)
        new_body: list[ast.stmt] = []
        if self.preserve_docstrings and docstring:
            new_body.append(ast.Expr(value=ast.Constant(value=docstring)))

        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                transformed = self.visit(child)
                if transformed:
                    new_body.append(transformed)
            elif isinstance(child, ast.ClassDef):
                transformed = self.visit(child)
                if transformed:
                    new_body.append(transformed)
            elif isinstance(child, (ast.AnnAssign, ast.Assign)):
                new_body.append(child)

        if not new_body:
            start_ln = node.lineno
            end_ln = getattr(node, "end_lineno", start_ln)
            new_body = self._create_ellipsis_body(None, start_ln, end_ln)

        node.body = new_body
        return node


class ModuleSkeletonFilter(ast.NodeTransformer):
    """
    Cleans top-level statements to retain only definitions, exports, and imports.
    """

    def __init__(self, transformer: SkeletonTransformer):
        self.transformer = transformer

    def visit_Module(self, node: ast.Module) -> ast.Module:
        new_body: list[ast.stmt] = []
        module_doc = ast.get_docstring(node)
        if self.transformer.preserve_docstrings and module_doc:
            new_body.append(ast.Expr(value=ast.Constant(value=module_doc)))

        for stmt in node.body:
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                new_body.append(stmt)
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                transformed = self.transformer.visit(stmt)
                if transformed:
                    new_body.append(transformed)
            elif isinstance(stmt, ast.AnnAssign):
                new_body.append(stmt)
            elif isinstance(stmt, ast.Assign):
                is_constant_or_export = False
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        if target.id == "__all__" or target.id.isupper():
                            is_constant_or_export = True
                            break
                if is_constant_or_export:
                    new_body.append(stmt)

        node.body = new_body
        return node


def compress_source(
    source_code: str,
    preserve_docstrings: bool = True,
    preserve_private: bool = True,
    include_line_numbers: bool = False,
) -> str:
    """
    Parses raw source code into an AST and returns a syntactically valid,
    cleanly unparsed structural skeleton.
    """
    tree = ast.parse(source_code)
    transformer = SkeletonTransformer(
        preserve_docstrings=preserve_docstrings,
        preserve_private=preserve_private,
        include_line_numbers=include_line_numbers,
    )
    module_filter = ModuleSkeletonFilter(transformer)
    compressed_tree = module_filter.visit(tree)
    ast.fix_missing_locations(compressed_tree)
    output = ast.unparse(compressed_tree)

    if transformer.line_markers:
        for token, line_range in transformer.line_markers.items():
            output = output.replace(token, f"...  # {line_range}")

    return output


def extract_symbols(source_code: str) -> list[SymbolInfo]:
    """
    Extracts all classes, functions, and top-level definitions with metadata.
    """
    tree = ast.parse(source_code)
    symbols: list[SymbolInfo] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            symbols.append(
                SymbolInfo(
                    name=node.name,
                    kind="class",
                    line_number=node.lineno,
                    end_line_number=getattr(node, "end_lineno", node.lineno),
                    docstring=ast.get_docstring(node),
                )
            )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kind = "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function"
            params = [arg.arg for arg in node.args.args]
            ret_type = ast.unparse(node.returns) if node.returns else None
            symbols.append(
                SymbolInfo(
                    name=node.name,
                    kind=kind,
                    line_number=node.lineno,
                    end_line_number=getattr(node, "end_lineno", node.lineno),
                    docstring=ast.get_docstring(node),
                    parameters=params,
                    return_type=ret_type,
                )
            )

    return symbols


def extract_symbol_source(source_code: str, symbol_name: str) -> Optional[Tuple[int, int, str]]:
    """
    Extracts the full original source slice for a named class, function, or Class.method.
    Returns (start_line, end_line, snippet) or None if not found.
    """
    tree = ast.parse(source_code)
    lines = source_code.splitlines()
    parts = symbol_name.split(".", 1)

    target_node: Optional[ast.AST] = None
    if len(parts) == 2:
        cls_name, method_name = parts
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == cls_name:
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                        target_node = child
                        break
            if target_node is not None:
                break
    else:
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol_name:
                target_node = node
                break
        if target_node is None:
            # Fallback to nested methods/functions if unambiguous
            for node in ast.walk(tree):
                if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol_name:
                    target_node = node
                    break

    if target_node is None:
        return None

    decorator_list = getattr(target_node, "decorator_list", [])
    start_ln = min([d.lineno for d in decorator_list] + [target_node.lineno])  # type: ignore[attr-defined]
    end_ln = getattr(target_node, "end_lineno", target_node.lineno)  # type: ignore[attr-defined]
    snippet = "\n".join(lines[start_ln - 1 : end_ln])
    return start_ln, end_ln, snippet
