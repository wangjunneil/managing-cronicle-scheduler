"""Cronicle REST API async client."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from dotenv import load_dotenv


class CronicleError(Exception):
    pass


class CronicleClient:
    """Async HTTP client for the Cronicle REST API."""

    def __init__(self) -> None:
        load_dotenv()
        self._base_url = os.environ["CRONICLE_BASE_URL"].rstrip("/")
        self._api_key = os.environ["CRONICLE_API_KEY"]
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> CronicleClient:
        self._client = httpx.AsyncClient(
            headers={"X-API-Key": self._api_key},
            follow_redirects=True,
            timeout=30.0,
        )
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self._client:
            await self._client.aclose()

    async def _post(self, path: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self._base_url}/api/app/{path}/v1"
        resp = await self._client.post(url, json=data or {})  # type: ignore[union-attr]
        resp.raise_for_status()
        result: dict[str, Any] = resp.json()
        if result.get("code") != 0:
            raise CronicleError(
                f"{result.get('description', 'Unknown error')} (code: {result.get('code')})"
            )
        return result

    async def get_schedule(self, offset: int = 0, limit: int = 50) -> dict[str, Any]:
        return await self._post("get_schedule", {"offset": offset, "limit": limit})

    async def get_event(self, id: str | None = None, title: str | None = None) -> dict[str, Any]:
        data: dict[str, Any] = {}
        if id:
            data["id"] = id
        if title:
            data["title"] = title
        return await self._post("get_event", data)

    async def create_event(
        self,
        title: str,
        enabled: int = 1,
        category: str = "",
        plugin: str = "",
        target: str = "",
        event_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = {
            "title": title,
            "enabled": enabled,
            "category": category or os.environ.get("CRONICLE_DEFAULT_CATEGORY", "cmp6jqxkx01"),
            "plugin": plugin or os.environ.get("CRONICLE_DEFAULT_PLUGIN", "urlplug"),
            "target": target or os.environ.get("CRONICLE_DEFAULT_TARGET", "allgrp"),
        }
        if event_data:
            data.update(event_data)
        return await self._post("create_event", data)

    async def update_event(self, id: str, event_data: dict[str, Any] | None = None) -> dict[str, Any]:
        data: dict[str, Any] = {"id": id}
        if event_data:
            data.update(event_data)
        return await self._post("update_event", data)

    async def delete_event(self, id: str) -> dict[str, Any]:
        return await self._post("delete_event", {"id": id})

    async def get_event_history(
        self, id: str, offset: int = 0, limit: int = 50
    ) -> dict[str, Any]:
        return await self._post("get_event_history", {"id": id, "offset": offset, "limit": limit})

    async def get_history(self, offset: int = 0, limit: int = 50) -> dict[str, Any]:
        return await self._post("get_history", {"offset": offset, "limit": limit})

    async def run_event(
        self,
        id: str | None = None,
        title: str | None = None,
        event_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {}
        if id:
            data["id"] = id
        if title:
            data["title"] = title
        if event_data:
            data.update(event_data)
        return await self._post("run_event", data)

    async def get_job_status(self, id: str) -> dict[str, Any]:
        return await self._post("get_job_status", {"id": id})

    async def get_active_jobs(self) -> dict[str, Any]:
        return await self._post("get_active_jobs")

    async def update_job(self, id: str, job_data: dict[str, Any]) -> dict[str, Any]:
        return await self._post("update_job", {"id": id, **job_data})

    async def abort_job(self, id: str) -> dict[str, Any]:
        return await self._post("abort_job", {"id": id})

    async def get_master_state(self) -> dict[str, Any]:
        return await self._post("get_master_state")

    async def update_master_state(self, enabled: int) -> dict[str, Any]:
        return await self._post("update_master_state", {"enabled": enabled})

    async def create_one_shot_event(
        self,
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
        """Create a one-shot event that auto-disables/deletes after execution.

        Uses Chain Reaction: creates a cleanup event (urlplug calling
        update_event or delete_event API) and links it to the task event.
        """
        category = category or os.environ.get("CRONICLE_DEFAULT_CATEGORY", "cmp6jqxkx01")
        target = target or os.environ.get("CRONICLE_DEFAULT_TARGET", "allgrp")
        plugin = plugin or os.environ.get("CRONICLE_DEFAULT_PLUGIN", "urlplug")

        # Step 1: Create the task event
        task_data: dict[str, Any] = {
            "title": title,
            "enabled": enabled,
            "category": category,
            "plugin": plugin,
            "target": target,
            "timing": timing,
            "params": params,
        }
        if event_data:
            task_data.update(event_data)

        task_result = await self._post("create_event", task_data)
        task_id: str = task_result["id"]

        # Step 2: Create the cleanup event
        if cleanup:
            cleanup_api = "update_event"
            cleanup_body = {"id": task_id, "enabled": 0}
        else:
            cleanup_api = "delete_event"
            cleanup_body = {"id": task_id}

        cleanup_params: dict[str, Any] = {
            "method": "POST",
            "url": f"{self._base_url}/api/app/{cleanup_api}/v1",
            "headers": f"X-API-Key: {self._api_key}\nContent-Type: application/json\n",
            "data": json.dumps(cleanup_body),
        }

        cleanup_result = await self._post(
            "create_event",
            {
                "title": f"[cleanup] {title}",
                "enabled": 1,
                "category": category,
                "plugin": "urlplug",
                "target": target,
                "params": cleanup_params,
            },
        )
        cleanup_id: str = cleanup_result["id"]

        # Step 3: Link cleanup event to task via chain
        await self._post("update_event", {"id": task_id, "chain": cleanup_id})

        return {
            "code": 0,
            "task_id": task_id,
            "cleanup_id": cleanup_id,
            "cleanup_action": "disable" if cleanup else "delete",
            "description": (
                "One-shot event created. Task will be auto-disabled after execution."
                if cleanup
                else "One-shot event created. Task will be auto-deleted after execution."
            ),
        }
