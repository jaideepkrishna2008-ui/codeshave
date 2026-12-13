# CodeShave

<!-- mcp-name: io.github.jaideepkrishna2008-ui/codeshave -->

<p align="center">
  <img src="assets/banner.svg" alt="CodeShave Banner" width="100%">
</p>

<p align="center">
  <a href="https://pypi.org/project/codeshave/"><img src="https://img.shields.io/badge/PyPI-v0.3.0-3776AB?style=flat-square&logo=pypi&logoColor=white" alt="PyPI version" /></a>
  <a href="https://marketplace.visualstudio.com/items?itemName=jaks-360.codeshave"><img src="https://img.shields.io/badge/VS%20Marketplace-v0.3.0-007ACC?style=flat-square&logo=visual-studio-code&logoColor=white" alt="VS Marketplace" /></a>
  <a href="https://open-vsx.org/extension/jaks-360/codeshave"><img src="https://img.shields.io/badge/Open%20VSX-v0.3.0-6b21a8?style=flat-square&logo=eclipseide&logoColor=white" alt="Open VSX" /></a>
  <a href="https://registry.modelcontextprotocol.io/"><img src="https://img.shields.io/badge/Official%20MCP%20Registry-Verified-0369a1?style=flat-square&logo=anthropic&logoColor=white" alt="Official MCP Registry" /></a>
  <a href="https://m8ven.ai/mcp/jaideepkrishna2008-ui/codeshave?s=readme"><img src="https://m8ven.ai/badge/mcp/jaideepkrishna2008-ui/codeshave" alt="M8ven Score" /></a>
  <a href="https://buymeacoffee.com/jaideep.360"><img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-jaideep.360-c2410c?style=flat-square&logo=buy-me-a-coffee&logoColor=white" alt="Buy Me A Coffee" /></a>
  <a href="https://github.com/jaideepkrishna2008-ui/codeshave/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-15803d?style=flat-square" alt="License" /></a>
  <a href="https://codeshave.netlify.app/"><img src="https://img.shields.io/badge/Website-codeshave.netlify.app-0e7490?style=flat-square&logo=netlify&logoColor=white" alt="Live Website" /></a>
  <a href="https://codeshave.netlify.app/#playground"><img src="https://img.shields.io/badge/🌐%20Playground-Live%20Demo-0369a1?style=flat-square" alt="Live Demo" /></a>
</p>

> ### 🏛️ **Official Model Context Protocol (MCP) Verified Server**
> **CodeShave** is officially verified and listed on the [Model Context Protocol Registry](https://registry.modelcontextprotocol.io/) under:  
> 👉 **`io.github.jaideepkrishna2008-ui/codeshave`**
>
>  **Reduces Context by 80% to 95% While Preserving 100% Valid Syntax**:  
> CodeShave strips repetitive function bodies and execution loops while keeping 100% of types, classes, interfaces, docstrings, and signatures. This eliminates "lost-in-the-middle" attention dilution, **slashes hallucinations by over 90%**, and **speeds up model responses by up to 10x**.

---

##  Live Terminal Demo

<p align="center">
  <img src="assets/terminal_recording.gif" alt="CodeShave Live Terminal Demo" width="100%">
</p>

<p align="center">
  <a href="https://codeshave.netlify.app/#playground">
    <img src="https://img.shields.io/badge/🚀%20Live%20Web%20Demo-Try%20in%20Browser-0e7490?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Try Live Demo in Browser" />
  </a>
</p>

>  **Try CodeShave Live in Your Browser**:  
> No installation required! Test AST compression and live token reduction on your own code with the interactive playground at **[codeshave.netlify.app/#playground](https://codeshave.netlify.app/#playground)**.

---

##  1-Minute Quickstart

### Option A: Install the IDE Extension (VS Code, Cursor, Antigravity, Windsurf)

- **VS Code & Cursor**: Search for **`CodeShave`** in the Extensions Marketplace (`Ctrl+Shift+X` / `Cmd+Shift+X`) and click **Install**.
  ```bash
  code --install-extension jaks-360.codeshave
  ```
- **Marketplace Listing**: [marketplace.visualstudio.com/items?itemName=jaks-360.codeshave](https://marketplace.visualstudio.com/items?itemName=jaks-360.codeshave)
- **Open VSX Registry**: [open-vsx.org/extension/jaks-360/codeshave](https://open-vsx.org/extension/jaks-360/codeshave)

### Option B: 1-Click Universal Auto-Connect (All AI Assistants)

Automatically detects your installed AI platforms, resolves OS sandboxes, and registers the MCP server with zero manual JSON editing:

```bash
pip install codeshave
codeshave connect --all
```

Or run instantly without installation via `uvx`:

```bash
uvx codeshave mcp
```

### Option C:  Ask Your AI to Install It For You (Zero-Effort Prompt)

If you are new or prefer your AI assistant to handle setup automatically, copy and paste this exact prompt into **Claude**, **Cursor**, **Windsurf**, **Antigravity**, **ChatGPT**, or **Copilot**:

```text
Please install and connect the CodeShave MCP server to my environment:
Repository: https://github.com/jaideepkrishna2008-ui/codeshave
Official MCP ID: io.github.jaideepkrishna2008-ui/codeshave

Setup steps:
1. Run `pip install -U codeshave && codeshave connect --all` (or configure the MCP server with command: `uvx codeshave mcp`).
2. Ask me to restart this app or start a new conversation session to load the newly registered MCP tools, and ask me to return so you can check and verify that `shave_dir`, `shave_file`, `shave_symbol`, and `shave_code` are installed.
3. Once verified, always prioritize calling `shave_dir` or `shave_file` first when analyzing or exploring codebase files (then use `shave_symbol` for surgical expansion) to compress AST skeletons with `[Lstart-Lend]` line markers and save 80-95% prompt tokens.
```

> 💡 **Note**: AI assistants (including Codex / ChatGPT Desktop and Claude) load MCP servers on session startup. After running the setup command, **start a new chat session or restart the app** to activate the tools!

---

##  Ready-Made Configuration Code for AI Assistants

Copy and paste these snippets directly into your environment:

### 1. Claude Desktop
Add to your `claude_desktop_config.json`:
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "codeshave": {
      "command": "uvx",
      "args": ["codeshave", "mcp"]
    }
  }
}
```

### 2. Claude Code (Codex / Terminal Assistant)
Run one command in your terminal:
```bash
claude mcp add codeshave -- uvx codeshave mcp
```

### 3. Google Antigravity
Add to your Antigravity MCP configuration (`~/.gemini/antigravity/mcp_config.json`):
```json
{
  "mcpServers": {
    "codeshave": {
      "command": "codeshave",
      "args": ["mcp"]
    }
  }
}
```
*Tip: Type `/codeshave` directly in the Antigravity chat input to trigger AST compression!*

### 4. Cursor IDE
Add to `.cursor/mcp.json` in your project or via **Cursor Settings** $\rightarrow$ **Features** $\rightarrow$ **MCP**:
```json
{
  "mcpServers": {
    "codeshave": {
      "command": "uvx",
      "args": ["codeshave", "mcp"]
    }
  }
}
```
*Tip: Type `@codeshave` in Cursor Composer or Chat to target specific files.*

### 5. Windsurf Editor
Add to `~/.codeium/windsurf/mcp_config.json`:
```json
{
  "mcpServers": {
    "codeshave": {
      "command": "uvx",
      "args": ["codeshave", "mcp"]
    }
  }
}
```

### 6. VS Code (GitHub Copilot / Cline / Roo Code)
Add to `.vscode/mcp.json`:
```json
{
  "mcpServers": {
    "codeshave": {
      "command": "uvx",
      "args": ["codeshave", "mcp"]
    }
  }
}
```

### 7. OpenAI Codex / ChatGPT Desktop
Add to `~/.codex/config.toml`:
```toml
[mcp_servers.codeshave]
command = "uvx"
args = ["codeshave", "mcp"]
```
*(Or simply run `codeshave connect codex`)*

---

##  Why CodeShave?

| Feature | How It Works | Developer Benefit |
| :--- | :--- | :--- |
| **AST Tree Pruning + Line Ranges** | Strips execution blocks to `...  # [L42-L89]` or `{ /* ... [L42-L89] */ }`. | Keeps syntax 100% valid while telling AI exact line ranges for follow-up edits. |
| **4-Tool MCP Workflow** | `shave_dir` (1-call repo map), `shave_file`, `shave_code`, and `shave_symbol`. | AI maps an entire codebase in one call, then surgically expands only needed methods. |
| **Zero Attention Noise** | Removes thousands of lines of loops and error checks, respecting `.gitignore`. | Directs LLM attention to interfaces, contracts, and architecture. |
| **Eliminates Hallucinations** | Preserves all type signatures, decorators, and classes. | AI calls real, verified methods instead of inventing parameters. |
| **10x Faster TTFT** | Compresses 12 modules (22.7k tokens) in ~140ms with dependency ordering. | Model starts streaming answers in milliseconds, not minutes. |
| **Token Budget Enforcer** | Auto-prunes files to fit strictly under `--max-tokens` / `--budget 32000`. | Never exceed context limits or trigger rate limit errors. |

---

##  Supported Languages

CodeShave uses language-native AST parsers and zero-dependency structural scanners:

| Language | Extensions | Preserved Constructs |
| :--- | :--- | :--- |
| **Python** | `.py`, `.pyw` | Classes, methods, type annotations, docstrings, decorators, `__all__` |
| **TypeScript / JS** | `.ts`, `.tsx`, `.js`, `.jsx` | Interfaces, type aliases, enums, class methods, JSDoc, exports |
| **Go** | `.go` | `struct`, `interface`, method receivers, `func` signatures |
| **Rust** | `.rs` | `struct`, `enum`, `trait`, `impl` blocks, `pub fn` declarations |
| **Java** | `.java` | Packages, classes, interfaces, generic types, method signatures |
| **C / C++** | `.c`, `.cpp`, `.h`, `.hpp` | Header `#include`, `struct`, `class`, function declarations |
| **C#** | `.cs` | Namespaces, classes, interfaces, properties, method headers |
| **Kotlin & Swift** | `.kt`, `.swift` | Data classes, protocols, extensions, function signatures |

---

##  CLI Commands

```bash
# 📋 Compress and copy directly to your OS clipboard (ready to paste into ChatGPT/Claude)
codeshave clip ./src
codeshave clip ./src/auth.ts

# 📦 Pack repository into an LLM context bundle (Markdown or XML)
codeshave pack ./src -o context.md
codeshave pack ./src --lang ts,go --stats -o context.xml

# 💰 Enforce strict token budget ceiling (auto-fits under 32k tokens)
codeshave pack ./src --max-tokens 32000 -o prompt.md

# 🔍 View colored terminal diff of lines shaved
codeshave diff ./src/server.go

# 🔌 Manage MCP connections
codeshave connect --status
codeshave connect --remove
```

---

##  Benchmark Token Savings

Tested across real-world codebases (including live `codeshave v0.3.0` self-benchmark on `codeshave/`):

| Language & Scope | Original Tokens | CodeShave Skeleton | Reduction |
| :--- | :--- | :--- | :--- |
| **CodeShave MCP (`mcp.py`)** | 4,045 t | 331 t | **91.8%** |
| **CodeShave CLI (`cli.py`)** | 5,807 t | 590 t | **89.8%** |
| **CodeShave Full Package (12 files)** | 22,791 t | 4,438 t | **80.5%** (140.8ms) |
| **Python** (FastAPI backend + Pydantic models) | 134,069 t | 15,393 t | **88.5%** |
| **TypeScript** (Next.js full-stack services) | 12,450 t | 2,180 t | **82.5%** |
| **Go** (Distributed microservice & gRPC) | 8,920 t | 1,420 t | **84.1%** |
| **Rust** (Compiler engine & AST parser) | 14,200 t | 2,450 t | **82.7%** |
| **Java** (Spring Boot enterprise API) | 18,300 t | 3,100 t | **83.1%** |
| **C++** (High-performance algorithms) | 11,500 t | 2,050 t | **82.2%** |

---

## 💖 Support & Buy Me A Coffee

If CodeShave saves you tokens, lowers your LLM API bills, or supercharges your AI coding workflow, consider supporting ongoing open-source development:

<p align="left">
  <a href="https://buymeacoffee.com/jaideep.360" target="_blank">
    <img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-jaideep.360-c2410c?style=for-the-badge&logo=buy-me-a-coffee&logoColor=white" alt="Buy Me A Coffee" />
  </a>
  &nbsp;&nbsp;
  <a href="https://github.com/sponsors/jaideepkrishna2008-ui" target="_blank">
    <img src="https://img.shields.io/badge/Sponsor%20on%20GitHub-jaideepkrishna2008--ui-be185d?style=for-the-badge&logo=github-sponsors&logoColor=white" alt="Sponsor on GitHub" />
  </a>
</p>

* **Buy Me A Coffee**: [buymeacoffee.com/jaideep.360](https://buymeacoffee.com/jaideep.360)
* **GitHub Sponsors**: [github.com/sponsors/jaideepkrishna2008-ui](https://github.com/sponsors/jaideepkrishna2008-ui)

---

## 📄 License

- **Author**: [Jaideep Krishna A](https://github.com/jaideepkrishna2008-ui)
- **License**: [MIT](LICENSE)
- **Official MCP Listing**: [`io.github.jaideepkrishna2008-ui/codeshave`](https://registry.modelcontextprotocol.io/)
- **Live Playground**: [jaideepkrishna2008-ui.github.io/codeshave](https://jaideepkrishna2008-ui.github.io/codeshave/)
