# AGENTS.md

## Cronicle MCP Server

这是一个 Cronicle 定时调度系统的 MCP 服务，提供 15 个工具用于管理定时事件、作业和调度器状态。

### 工具列表

| 工具 | 说明 | 权限要求 |
|---|---|---|
| `get_schedule` | 获取事件列表（分页） | 任意 |
| `get_event` | 获取单个事件详情 | 任意 |
| `create_event` | 创建新事件 | create_events |
| `create_one_shot_event` | 创建一次性任务（执行后自动禁用/删除） | create_events, edit_events |
| `update_event` | 更新已有事件 | edit_events |
| `delete_event` | 删除事件 | delete_events |
| `get_event_history` | 获取事件历史作业 | 任意 |
| `get_history` | 获取全局历史作业 | 任意 |
| `run_event` | 立即触发事件执行 | run_events |
| `get_job_status` | 查询作业状态 | 任意 |
| `get_active_jobs` | 获取活跃作业列表 | 任意 |
| `update_job` | 更新运行中作业 | edit_events |
| `abort_job` | 中止运行中作业 | abort_events |
| `get_master_state` | 获取调度器状态 | 任意 |
| `update_master_state` | 启停调度器 | state_update |

### 环境配置

配置通过 `.env` 文件管理，包含以下变量：

- `CRONICLE_BASE_URL`：Cronicle 服务地址
- `CRONICLE_API_KEY`：32 位十六进制 API Key
- `CRONICLE_DEFAULT_CATEGORY`：创建事件时的默认分类 ID（默认 `cmp6jqxkx01`）
- `CRONICLE_DEFAULT_TARGET`：创建事件时的默认目标（默认 `allgrp`）
- `CRONICLE_DEFAULT_PLUGIN`：创建事件时的默认插件 ID（默认 `urlplug`）

`.env` 文件已加入 `.gitignore`，不会提交到仓库。

### 常用命令

```bash
uv sync                          # 安装依赖
uv run managing-cronicle-scheduler          # 启动（stdio）
uv run python -m compileall src  # 语法检查
```

### 开发说明

- `client.py`：封装 Cronicle REST API 的异步 HTTP 客户端，使用 httpx
- `server.py`：基于 FastMCP 的 MCP 服务端，定义 15 个 @mcp.tool
- API 通信使用 X-API-Key header 鉴权，自动跟随 302 重定向
