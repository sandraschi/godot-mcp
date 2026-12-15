# AGENTS.md — godot-mcp Context

**Repo**: godot-mcp — AI-driven Godot 4.4 engine control via MCP + game builder pipeline  
**Version**: 0.5.0-beta.1 (95+ MCP tools)  
**Python**: 3.10+ | **FastMCP**: 3.2.0+ | **Godot**: 4.4 | **Frontend**: Vite 7 + React 19

## Essential Paths

| Path | Purpose |
|------|---------|
| `src/godot_mcp/server.py` | FastMCP server + FastAPI gateway (port 10993) |
| `src/godot_mcp/services/godot_bridge.py` | TCP bridge client to Godot (port 9080) |
| `src/godot_mcp/bridge/mcp_bridge.gd` | GDScript autoload — TCP server inside Godot |
| `src/godot_mcp/game_builder/` | AI game-from-prompt pipeline (6 tools) |
| `src/godot_mcp/fleet/` | Cross-server fleet pipeline (6 tools) |
| `src/godot_mcp/itch/` | Butler/itch.io shipping (6 tools) |
| `src/godot_mcp/tools/core_tools.py` | Engine control + deterministic playtesting tools (31) |
| `src/godot_mcp/tools/docs_tools.py` | Godot documentation fetcher tool |
| `src/godot_mcp/services/splat_import.py` | 3D Gaussian splat parser (.ply/.spz) |
| `src/godot_mcp/bridge/shaders/gaussian_splat.gdshader` | Gaussian splat rendering shader |
| `src/godot_mcp/sampling/` | LLM sampling tools (2) |
| `src/godot_mcp/mcp_bridge/` | Cross-server MCP bridge tools (2) |
| `src/godot_mcp/workflows/` | Workflow engine + 3 built-in workflows |
| `webapp/` | Vite React dashboard (port 10992) |
| `templates/` | Godot project templates + export presets |
| `samples/` | Sample games + MCPB bundles |
| `native/` | Tauri 2.0 desktop wrapper |
| `docs/SPEC_GAME_BUILDER.md` | Game Builder architecture spec |
| `docs/SPEC_DETERMINISTIC_PLAYTESTING.md` | Deterministic playtesting implementation plan |
| `justfile` | Task runner — `just serve`, `just godot-bridge`, etc. |

## Module Registration

All tools register via `src/godot_mcp/tools/__init__.py` → `register_all(mcp)`. Each module has a `register(mcp)` function. New modules MUST be added to the `register_all` imports and calls.

## Key Dependencies

- **worldlabs-mcp** (port 10865): Called via `MCPBridgeClient` from `godot_mcp.mcp_bridge` for Marble world generation
- **Godot 4.4** (port 9080): TCP bridge using `mcp_bridge.gd` autoload
- **Butler** (`BUTLER_API_KEY`): itch.io CLI for shipping

## Conventions

- Annotations: standard MCP hint shapes — `_READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}`, `_MUTATING` with all-False hints (+ `_DESTRUCTIVE` with `destructiveHint: True` for shutdown-class tools) per module. (2026-10-02: replaced legacy `{"readonly": True}` / `{"mutating": True}` dicts, which clients silently ignore.)
- Docstrings: Args in `Annotated[T, Field(...)]`, return format in docstring body
- Types: Pydantic v2 (`model_dump`, `model_validate`), no legacy `dict()`/`parse_obj()`
- Linting: Ruff (Python), Biome (web)
- Ports: 10993 backend, 10992 frontend, 9080 Godot bridge

Install docs: follow mcp-central-docs/standards/AGENT_INSTALL_REFERENCE.md


## Fleet rules: line endings and branches

- Line endings are LF only (UTF-8, no BOM); only `.bat` and `.cmd` keep CRLF. The repo's
  `.gitattributes` (`* text=auto eol=lf`) and `.editorconfig` enforce this; do not remove or
  loosen them. If a tool wrote CRLF, convert your own files back to LF before committing, and
  never commit a whole-file line-ending diff.
- One trunk: work on the default branch. Do not leave `agent/*`, feature or WIP branches behind.
  If a risky change needs isolation, use a short-lived branch or worktree, rebase it onto the
  trunk, merge it and delete it before you finish.
- Before pushing, `git fetch` and rebase onto the remote trunk. Never force-push the trunk.
- Full rules: `mcp-central-docs/templates/agent_kit/AGENTS.md` and
  `mcp-central-docs/standards/GIT_AND_GITHUB.md`.
