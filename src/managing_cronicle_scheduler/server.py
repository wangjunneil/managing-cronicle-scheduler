"""Cronicle MCP server — 15 tools wrapping the Cronicle REST API."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Any

from mcp.server.fastmcp import FastMCP

from managing_cronicle_scheduler.client import CronicleClient, CronicleError

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "managing-cronicle-scheduler",
    instructions=(
        "Cronicle timed task scheduler MCP server. Use these tools to manage "
        "scheduled events, create one-shot tasks, run jobs on-demand, "
        "monitor job status, and control the scheduler."
    ),
)


@mcp.tool(
    name="get_schedule",
    description="获取 Cronicle 中所有定时事件列表，支持 offset/limit 分页。",
)
async def get_schedule(offset: int = 0, limit: int = 50) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_schedule(offset, limit)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_event",
    description="根据事件 ID 或标题（精确匹配、区分大小写）获取单个事件详细信息。",
)
async def get_event(id: str | None = None, title: str | None = None) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_event(id, title)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="create_event",
    description="创建新的定时事件。只需提供 title 即可，enabled 默认 1，category/target/plugin 默认从环境变量读取。可选字段通过 event_data 传入，如 timing（定时配置）、params（插件参数）、timeout（超时秒数）、notes（备注）、web_hook（回调 URL）等。",
)
async def create_event(
    title: str,
    enabled: int = 1,
    category: str = "",
    plugin: str = "",
    target: str = "",
    event_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.create_event(title, enabled, category, plugin, target, event_data)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="update_event",
    description="更新已有事件的配置，只传需要修改的字段即可，需提供事件 ID。",
)
async def update_event(id: str, event_data: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.update_event(id, event_data)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="delete_event",
    description="删除指定事件（事件不能有正在运行的作业）。",
)
async def delete_event(id: str) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.delete_event(id)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_event_history",
    description="获取指定事件的历史完成作业记录，按时间倒序排列。",
)
async def get_event_history(id: str, offset: int = 0, limit: int = 50) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_event_history(id, offset, limit)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_history",
    description="获取所有事件的全局历史完成作业记录，按时间倒序排列。",
)
async def get_history(offset: int = 0, limit: int = 50) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_history(offset, limit)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="run_event",
    description="立即手动触发一个事件执行，不等待定时调度，等同于 UI 中的 Run Now。",
)
async def run_event(
    id: str | None = None,
    title: str | None = None,
    event_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.run_event(id, title, event_data)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_job_status",
    description="查询指定作业的当前状态，包括进度、CPU/内存使用、执行结果等。",
)
async def get_job_status(id: str) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_job_status(id)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_active_jobs",
    description="获取当前所有正在运行的活跃作业列表。",
)
async def get_active_jobs() -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_active_jobs()
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="update_job",
    description="更新运行中作业的配置（超时、重试次数、通知邮箱、资源限制等），需提供作业 ID 和要修改的字段。",
)
async def update_job(id: str, job_data: dict[str, Any]) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.update_job(id, job_data)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="abort_job",
    description="强制中止一个正在运行的作业。",
)
async def abort_job(id: str) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.abort_job(id)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="get_master_state",
    description="获取 Cronicle 调度器的启停状态。",
)
async def get_master_state() -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.get_master_state()
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="update_master_state",
    description="启用或暂停整个 Cronicle 调度系统，enabled 传 1 启用、0 暂停。",
)
async def update_master_state(enabled: int) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.update_master_state(enabled)
    except CronicleError as e:
        return {"error": str(e)}


@mcp.tool(
    name="create_one_shot_event",
    description=(
        "创建一次性定时事件，执行完成后自动禁用或删除，用于非循环的调度任务。"
        "必传 title、timing、params。"
        "timing 示例：{\"hours\":[15],\"minutes\":[0]} 表示下午3点。"
        "params 按 plugin 填写：urlplug 需要 method/url/headers/data；shellplug 需要 script。"
        "cleanup 为 true（默认）时执行后禁用事件，false 时执行后删除事件。"
        "内部使用 Chain Reaction 机制：任务事件执行完成后自动触发清理事件来禁用/删除自身。"
    ),
)
async def create_one_shot_event(
    title: str,
    timing: dict[str, Any],
    params: dict[str, Any],
    enabled: int = 1,
    category: str = "",
    plugin: str = "",
    target: str = "",
    event_data: dict[str, Any] | None = None,
    cleanup: bool = True,
) -> dict[str, Any]:
    try:
        async with CronicleClient() as c:
            return await c.create_one_shot_event(
                title, timing, params, enabled, category, plugin, target, event_data, cleanup
            )
    except CronicleError as e:
        return {"error": str(e)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Cronicle MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="MCP transport. Desktop MCP clients normally use stdio.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host for HTTP transports")
    parser.add_argument("--port", type=int, default=8000, help="Port for HTTP transports")
    parser.add_argument("--log-level", default="INFO", help="Python logging level")
    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stderr,
    )

    if args.transport in {"sse", "streamable-http"}:
        mcp.settings.host = args.host
        mcp.settings.port = args.port

    logger.info("Starting Cronicle MCP server with %s transport", args.transport)
    mcp.run(transport=args.transport)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
