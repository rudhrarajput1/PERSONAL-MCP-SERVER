# Personal MCP Server

A local MCP server that gives any AI client (Claude Desktop, etc.)
access to my personal tools — currently an AI news widget and an
offline-capable AI chat that can use a configurable OpenAI-compatible
online API and fall back to Ollama or another configured backend.

> **Why:** I wanted AI tools that work in a flight-mode / dead-Wi-Fi
> situation without reconfiguring anything.

# Personal-use and AI notice

This project is intended for individual use on your own device. It does not scan your personal files. Bookmarks are saved in `bookmarks.json` alongside the server, and tool activity is logged in `mcp_activity.log`; the tracker does not intentionally log prompts, but it does record tool names, durations, outcomes, and error messages. Check logs for sensitive details before sharing them. The server does not send these files to the project author, but if the project folder is in a cloud-synced or shared location, that service may sync or share them according to its settings.

When online AI is used, your prompt is sent to the configured AI provider. If the online request fails, the same prompt may be sent to your configured offline backend, which could be a local service or a custom command. Avoid entering passwords, payment details, private messages, confidential documents, or other sensitive information. Review the provider's privacy, data-retention, and acceptable-use policies before using it.

Keep `ONLINE_API_KEY` or `GEMINI_API_KEY` in environment variables; never put API keys in source files or Git commits. Use news headlines and links in accordance with the RSS source's terms, and follow applicable laws and service policies where you use the project.


## Architecture

```
MCP Client (Claude Desktop)
       │ stdio
       ▼
Personal MCP Server (Python)
 ├── AI News Widget → [news RSS feeds] → bookmarks.json
 └── AI Chat → [Online?] ──▶ Configured OpenAI-compatible API
               └─Offline──▶ Configured local/custom backend
```

## Tech stack

`Python` · `MCP (stdio transport)` · `OpenAI-compatible APIs` · `Ollama` · `feedparser` · `JSON`

## Tools exposed

### AI News
| Tool | What it does |
|---|---|
| `get_latest_news(category, limit)` | Fetch latest headlines for "AI", "ML", or "Tech" |
| `save_news(title, link, source, category)` | Bookmark an article |
| `list_saved_news(query)` | List saved articles, optionally filtered |
| `remove_saved_news(link)` | Remove a bookmark |
| `list_categories()` | List available categories |

### AI Chat (online/offline fallback)
| Tool | What it does |
|---|---|
| `ai_chat(prompt, force_offline)` | Sends a prompt to the configured online API if available, otherwise tries the configured local/custom backend |
| `check_connectivity()` | Reports online status and which backend would currently be used |

## Why these design choices

- **JSON over SQLite for bookmarks**: simplicity — no database
  dependency for what is currently a single-user, low-volume list.
  Would move to SQLite if this needed concurrent access or querying
  at scale.
- **Offline model**: the default is `llama3:8b`, chosen for a reasonable
  speed/quality tradeoff on consumer hardware. Set `OFFLINE_MODEL` to
  select another model; Qwen2.5 and Kimi K2 have also been tested.
- **stdio transport**: matches how Claude Desktop launches local MCP
  servers as a subprocess — no network port needed for local use.

## Limitations

- Local model quality is noticeably lower than a capable remote online model for complex,
  multi-step reasoning — fine for quick lookups, not a full
  replacement.
- News fetching depends on the upstream RSS feeds staying available
  and unchanged; a dead/unreachable feed returns a clear error object
  instead of failing silently, but there's no retry/backoff logic yet.
- Connectivity check is a best-effort socket probe, not a guarantee that
  the configured online API is reachable or authenticated.

## Setup

Ollama is optional. The default offline option uses an OpenAI-compatible local server, while setup
works without Ollama if you use the online API or a custom backend. Setup asks before downloading
a model and defaults to no. Set `OLLAMA_PULL_MODEL=yes` only when you explicitly approve unattended
model installation.

```powershell
$env:OFFLINE_BACKEND_TYPE = "custom"
$env:OFFLINE_CUSTOM_CMD = "python C:\path\to\custom_backend.py"
```

```bash
python setup.py
```

This installs the Python dependencies and reports whether the configured online and offline backends
are ready. It downloads an Ollama model only after explicit approval. Set `ONLINE_API_KEY`
(or `GEMINI_API_KEY`) for the online path.

**Offline AI fallback:**
- Default OpenAI-compatible backend: `OFFLINE_BACKEND_TYPE=openai` (the default).
- Optional variables: `OFFLINE_BASE_URL` and `OFFLINE_MODEL`.
- Set `ONLINE_API_KEY` as an environment variable for the online path (optional).
- `GEMINI_API_KEY` is also supported as an alternative environment variable for the online path.
- Custom backend: set `OFFLINE_BACKEND_TYPE=custom` and `OFFLINE_CUSTOM_CMD` to a command that
  reads the prompt from stdin and prints the answer to stdout.
  Arguments and executable paths containing spaces should be quoted.
- No fallback: set `OFFLINE_BACKEND_TYPE=none` explicitly.

## Run it

```bash
python personal_MCP_server.py
```

Runs over stdio and waits for an MCP client to connect — no output
on its own is expected.

## Connect it to Claude Desktop

```json
{
  "mcpServers": {
    "personal-mcp-server": {
      "command": "/full/path/to/venv/Scripts/python.exe",
      "args": ["/full/path/to/personal_MCP_server.py"]
    }
  }
}
```

## License

MIT — see [LICENSE](LICENSE).

## Status

Actively developed — tools are being added as new personal projects
come online. Run the automated tests with:

```bash
python -m unittest discover -s tests -v
```
