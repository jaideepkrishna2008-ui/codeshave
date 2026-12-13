# Contributing to CodeShave

Thank you for your interest in contributing to **CodeShave**!

## Development Setup

CodeShave uses Python `>=3.10` with zero external runtime dependencies.

1. Clone the repository and install it in editable mode:
   ```bash
   git clone https://github.com/jaideepkrishna2008-ui/codeshave.git
   cd codeshave
   pip install -e .
   ```

2. Run the test suite:
   ```bash
   python -m pytest tests
   ```

## Project Structure

- `codeshave/` — Core Python package (`cli.py`, `parser.py`, `languages.py`, `mcp.py`, `connect.py`, `estimator.py`, `formatters.py`, `graph.py`)
- `tests/` — Unit and integration test suite
- `vscode-extension/` — VS Code / Open VSX extension wrapper
- `docs/` — Interactive live playground website

## Pull Request Process

1. Fork the repository and create a focused branch from `main` (e.g., `fix/parser-rust-edge-case` or `feat/swift-parser`).
2. Keep changes minimal, well-scoped, and ensure all tests pass via `python -m pytest tests`.
3. Add or update tests covering any parser, CLI, or MCP behavior changes.
4. Open a pull request against `main` with a clear summary of the change and verification results.

## Community Guidelines

Please review and follow our [Code of Conduct](CODE_OF_CONDUCT.md) in all project interactions.
