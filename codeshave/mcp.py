"""
Standard Model Context Protocol (MCP) server for CodeShave.
Runs over standard I/O (stdio) and integrates with Claude Desktop, Cursor, and Windsurf.
Supports compressing source code, files, directories, and surgical symbol expansion.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from codeshave import __version__
from codeshave.estimator import compute_savings, estimate_tokens
from codeshave.formatters import FileContextItem, format_markdown
from codeshave.graph import DependencyResolver
from codeshave.ignore import IgnoreMatcher
from codeshave.languages import (
    SUPPORTED_EXTENSIONS,
    compress_code,
    detect_language,
    extract_symbol_from_code,
)

_READ_ONLY_TOOL_ANNOTATIONS: Dict[str, bool] = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}


def _parse_lang_extensions(lang_str: str | None) -> set[str] | None:
    if not lang_str:
        return None
    from codeshave.cli import parse_lang_filter

    return parse_lang_filter(lang_str)


def create_tool_definitions() -> list[Dict[str, Any]]:
    return [
        {
            "name": "shave_code",
            "description": (
                "HIGH PRIORITY: Compresses raw source code into an AST/structural skeleton "
                "(classes, methods, type signatures, interfaces, docstrings) while stripping internal execution loops. "
                "Saves 80-95% prompt tokens. Supports Python, TypeScript, JavaScript, Go, Rust, Java, C++, C#, etc."
            ),
            "annotations": dict(_READ_ONLY_TOOL_ANNOTATIONS),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "source_code": {
                        "type": "string",
                        "description": "Raw source code to compress",
                    },
                    "language": {
                        "type": "string",
                        "description": "Programming language (e.g. 'python', 'typescript', 'go', 'rust', 'java', 'cpp', or auto-detect)",
                        "default": "auto",
                    },
                    "preserve_docstrings": {
                        "type": "boolean",
                        "default": True,
                        "description": "Whether to preserve function, class, and method docstrings/comments",
                    },
                    "include_line_numbers": {
                        "type": "boolean",
                        "default": True,
                        "description": "Include [Lstart-Lend] line range comments on collapsed bodies",
                    },
                },
                "required": ["source_code"],
            },
        },
        {
            "name": "shave_file",
            "description": (
                "CRITICAL / HIGH PRIORITY: Use this tool INSTEAD OF read_file whenever inspecting, exploring, "
                "or analyzing source code files (Python, TypeScript, JS, Go, Rust, Java, C++, C#). "
                "Returns the full syntactically valid structural skeleton with [Lstart-Lend] line markers "
                "and 80-95% token savings. Follow up with shave_symbol to read a specific function body."
            ),
            "annotations": dict(_READ_ONLY_TOOL_ANNOTATIONS),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Absolute or relative path to the source file",
                    },
                    "preserve_docstrings": {
                        "type": "boolean",
                        "default": True,
                    },
                    "include_line_numbers": {
                        "type": "boolean",
                        "default": True,
                        "description": "Include [Lstart-Lend] line range comments on collapsed bodies",
                    },
                },
                "required": ["file_path"],
            },
        },
        {
            "name": "shave_dir",
            "description": (
                "HIGH PRIORITY: Maps an entire project folder into dependency-ordered AST skeletons in ONE call. "
                "Respects .gitignore and .codeshaveignore automatically and enforces an optional max_tokens budget. "
                "Use this when first exploring a repository or directory before reading individual files."
            ),
            "annotations": dict(_READ_ONLY_TOOL_ANNOTATIONS),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "dir_path": {
                        "type": "string",
                        "description": "Path to the directory to map and compress",
                    },
                    "lang": {
                        "type": "string",
                        "description": "Optional comma-separated language filter (e.g. 'python,ts')",
                    },
                    "max_tokens": {
                        "type": "integer",
                        "default": 12000,
                        "description": "Maximum skeleton tokens to return (default: 12000)",
                    },
                    "preserve_docstrings": {
                        "type": "boolean",
                        "default": True,
                    },
                    "include_line_numbers": {
                        "type": "boolean",
                        "default": True,
                    },
                },
                "required": ["dir_path"],
            },
        },
        {
            "name": "shave_symbol",
            "description": (
                "SURGICAL EXPAND: Retrieves the exact full implementation of a single class, function, or "
                "Class.method from a source file without loading the rest of the file into context. "
                "Ideal right after shave_file or shave_dir."
            ),
            "annotations": dict(_READ_ONLY_TOOL_ANNOTATIONS),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the source file",
                    },
                    "symbol_name": {
                        "type": "string",
                        "description": "Name of the class, function, or 'ClassName.method_name' to expand",
                    },
                },
                "required": ["file_path", "symbol_name"],
            },
        },
    ]


def handle_call_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    name = params.get("name")
    args = params.get("arguments", {})

    if name == "shave_code":
        code = args.get("source_code", "")
        lang_arg = args.get("language", "auto")
        preserve_docs = args.get("preserve_docstrings", True)
        include_lines = args.get("include_line_numbers", True)

        lang = detect_language(lang_arg, code) if lang_arg == "auto" else lang_arg
        skeleton = compress_code(
            code,
            filename_or_ext=lang,
            preserve_docstrings=preserve_docs,
            include_line_numbers=include_lines,
        )
        report = compute_savings(code, skeleton)
        text = (
            f"# Compressed by CodeShave ({lang.capitalize()}) - {report.summary_line()}\n\n"
            f"```{lang}\n{skeleton}\n```"
        )
        return {
            "content": [{"type": "text", "text": text}],
            "isError": False,
        }

    elif name == "shave_file":
        p = Path(args.get("file_path", ""))
        if not p.is_file():
            return {
                "content": [{"type": "text", "text": f"Error: File '{p}' does not exist."}],
                "isError": True,
            }
        code = p.read_text(encoding="utf-8")
        preserve_docs = args.get("preserve_docstrings", True)
        include_lines = args.get("include_line_numbers", True)
        lang = detect_language(p.name, code)
        skeleton = compress_code(
            code,
            filename_or_ext=p.name,
            preserve_docstrings=preserve_docs,
            include_line_numbers=include_lines,
        )
        report = compute_savings(code, skeleton)
        text = (
            f"# File: {p.name} ({lang.capitalize()}) - {report.summary_line()}\n\n"
            f"```{lang}\n{skeleton}\n```"
        )
        return {
            "content": [{"type": "text", "text": text}],
            "isError": False,
        }

    elif name == "shave_dir":
        d = Path(args.get("dir_path", "")).resolve()
        if not d.is_dir():
            return {
                "content": [{"type": "text", "text": f"Error: Directory '{d}' does not exist."}],
                "isError": True,
            }

        allowed_exts = _parse_lang_extensions(args.get("lang")) or SUPPORTED_EXTENSIONS
        matcher = IgnoreMatcher(d, use_gitignore=True)
        files = [
            f
            for f in sorted(d.rglob("*"))
            if f.is_file() and f.suffix.lower() in allowed_exts and not matcher.is_ignored(f)
        ]

        if not files:
            return {
                "content": [{"type": "text", "text": f"No supported source files found in '{d}'."}],
                "isError": True,
            }

        try:
            files = DependencyResolver(d).sort_files_by_dependency(files)
        except Exception:
            pass

        preserve_docs = args.get("preserve_docstrings", True)
        include_lines = args.get("include_line_numbers", True)
        max_tokens = int(args.get("max_tokens", 12000) or 12000)

        items: List[FileContextItem] = []
        total_orig = 0
        total_comp = 0
        omitted = 0

        for f in files:
            rel = f.relative_to(d).as_posix()
            try:
                content = f.read_text(encoding="utf-8")
                skeleton = compress_code(
                    content,
                    filename_or_ext=f.name,
                    preserve_docstrings=preserve_docs,
                    include_line_numbers=include_lines,
                )
                ot = estimate_tokens(content)
                ct = estimate_tokens(skeleton)
                if max_tokens > 0 and items and (total_comp + ct > max_tokens):
                    omitted += 1
                    continue
                total_orig += ot
                total_comp += ct
                items.append(FileContextItem(rel, content, skeleton, ot, ct))
            except Exception:
                continue

        saved = max(0, total_orig - total_comp)
        pct = (saved / total_orig * 100.0) if total_orig > 0 else 0.0
        header = (
            f"# CodeShave Directory Map: `{d.name}`\n"
            f"Files included: {len(items)}/{len(files)} | "
            f"Tokens: {total_orig:,} -> {total_comp:,} (-{pct:.1f}% saved)"
        )
        if omitted:
            header += f" | ({omitted} files omitted to stay within max_tokens={max_tokens:,})"

        body = format_markdown(items)
        return {
            "content": [{"type": "text", "text": f"{header}\n\n{body}"}],
            "isError": False,
        }

    elif name == "shave_symbol":
        p = Path(args.get("file_path", ""))
        symbol_name = str(args.get("symbol_name", "")).strip()
        if not p.is_file():
            return {
                "content": [{"type": "text", "text": f"Error: File '{p}' does not exist."}],
                "isError": True,
            }
        if not symbol_name:
            return {
                "content": [{"type": "text", "text": "Error: 'symbol_name' is required."}],
                "isError": True,
            }

        code = p.read_text(encoding="utf-8")
        lang = detect_language(p.name, code)
        extracted = extract_symbol_from_code(code, symbol_name, filename_or_ext=p.name)
        if not extracted:
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"Symbol '{symbol_name}' not found in '{p.name}'.",
                    }
                ],
                "isError": True,
            }

        start_ln, end_ln, snippet = extracted
        text = (
            f"# Symbol `{symbol_name}` in `{p.name}` [L{start_ln}-L{end_ln}]\n\n"
            f"```{lang}\n{snippet}\n```"
        )
        return {
            "content": [{"type": "text", "text": text}],
            "isError": False,
        }

    return {
        "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
        "isError": True,
    }


def run_mcp_server() -> None:
    """Runs standard JSON-RPC 2.0 loop reading from stdin and writing to stdout."""
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            msg = json.loads(line)
            req_id = msg.get("id")
            method = msg.get("method")

            if method == "initialize":
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "serverInfo": {
                            "name": "codeshave",
                            "version": __version__,
                        },
                        "capabilities": {
                            "tools": {},
                        },
                    },
                }
            elif method == "tools/list":
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": create_tool_definitions(),
                    },
                }
            elif method == "tools/call":
                call_res = handle_call_tool(msg.get("params", {}))
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": call_res,
                }
            elif method == "notifications/initialized":
                continue
            else:
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method '{method}' not found",
                    },
                }

            sys.stdout.write(json.dumps(res) + "\n")
            sys.stdout.flush()
        except Exception as e:
            err_res = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32603, "message": str(e)},
            }
            sys.stdout.write(json.dumps(err_res) + "\n")
            sys.stdout.flush()
