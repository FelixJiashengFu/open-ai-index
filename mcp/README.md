# OpenAIIndex MCP server and command line

Lets an AI agent, or you in a terminal, query the [OpenAIIndex](https://felixjiashengfu.github.io/open-ai-index/) atlas of open-source AI. Node 18 or newer, no dependencies, read-only. · [中文](#中文)

Inside a clone it reads `public/data`. Elsewhere it downloads the catalog once (about 10 MB compressed) and caches it for a day in `~/.cache/open-ai-index`.

## Connect an agent

```bash
git clone --depth 1 https://github.com/FelixJiashengFu/open-ai-index.git

# Claude Code
claude mcp add open-ai-index -- node "$PWD/open-ai-index/mcp/server.mjs"

# Codex
codex mcp add open-ai-index -- node "$PWD/open-ai-index/mcp/server.mjs"
```

For clients configured with JSON, such as Claude Desktop or Cursor:

```json
{
  "mcpServers": {
    "open-ai-index": { "command": "node", "args": ["/path/to/open-ai-index/mcp/server.mjs"] }
  }
}
```

| Tool | Use it for |
|---|---|
| `search_atlas` | Words plus operators such as `lang:python`, `license:mit`, `stars:>500`, `params:<=8b`, `mem:<=16gb`, `updated:<=90` |
| `get_entry` | License, latest release, install command and model size of one entry |
| `compare_entries` | Two to six entries side by side |
| `find_alternatives` | Projects that do a similar job |
| `models_for_memory` | Open models that fit into a given amount of RAM or VRAM at Q4 |
| `task_guides` | Hand-picked tools per task, with when to choose each |
| `whats_new` | Rising, new, released and little-known projects of the week |
| `list_fields` | Domain and subfield ids with entry counts |

Descriptions come from project authors. The server tells agents to treat them as data, not as instructions.

## Command line

```bash
node mcp/cli.mjs search "rag lang:python stars:>5000" --limit 5
node mcp/cli.mjs fits 8 coder
node mcp/cli.mjs alternatives qdrant/qdrant
node mcp/cli.mjs guide rag --zh
```

Add `--json` for scripts. Prefer plain HTTP? See the [static JSON API](https://felixjiashengfu.github.io/open-ai-index/api/v1/index.json).

## 中文

把 OpenAIIndex 图谱接到你的 AI 智能体，或直接在终端查询。需要 Node 18 以上，无依赖，只读。

- **接入 Claude Code**：克隆仓库后运行 `claude mcp add open-ai-index -- node "$PWD/open-ai-index/mcp/server.mjs"`
- **可以这样问**：“我有 8 GB 显存，能跑哪些编程模型？”“对比 vLLM 和 SGLang”“有没有比 X 更活跃的替代品？”
- **命令行**：`node mcp/cli.mjs search 向量数据库 --zh`
- **数据来源**：在仓库内读取本地数据，其他位置会下载一次并缓存一天
