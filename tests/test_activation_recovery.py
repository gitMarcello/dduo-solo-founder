"""Launcher, local API and native hook lifecycle with only Docker/host boundaries simulated."""
import io
import json
from functools import partial
from types import SimpleNamespace
from urllib.parse import urlsplit

import anyio
import httpx
import pytest
from sqlalchemy import select
from typer.testing import CliRunner

from dduo_solo_founder import cli_bridge, client_dispatch, hooks, launcher, main, mcp_server, project_config
from dduo_solo_founder.local_setup import NETWORK_EXHAUSTED, prepare_local_project
from dduo_solo_founder.models import Project, Turn


async def test_interrupted_activation_replay_and_new_chat(api_client, db_factory, tmp_path, monkeypatch):
    client, _ = api_client
    root = tmp_path / "Arduino"
    other = tmp_path / "Other"
    root.mkdir()
    other.mkdir()
    monkeypatch.setattr(project_config, "is_git_worktree", lambda _: False)
    first = prepare_local_project(root)
    foreign = prepare_local_project(other)
    descriptor = root / project_config.CONFIG_PATH
    original = descriptor.read_bytes()
    other_config = (other / project_config.CONFIG_PATH).read_bytes()
    project_id = first["id"]
    assert project_id != foreign["id"] and first["api_port"] != foreign["api_port"]
    monkeypatch.setattr(main.get_settings(), "backup_project_id", project_id)
    monkeypatch.setattr(hooks, "HOOK_STATE_DIR", tmp_path / "ledger")
    monkeypatch.setattr(hooks, "flush_client_telemetry", lambda *a, **k: None)
    monkeypatch.setattr(launcher, "require_docker", lambda: None)
    monkeypatch.setattr(launcher, "ensure_cli_bridge", lambda: "test")
    monkeypatch.setattr(launcher, "embeddings_configured", lambda pid: pid == project_id)
    network_restored = False
    running = False

    def compose(config, *args, **kwargs):
        nonlocal running
        assert config["id"] == project_id and args[:2] == ("up", "-d")
        assert kwargs["capture_output"]
        running = network_restored
        return SimpleNamespace(
            returncode=int(not running),
            stderr="all predefined address pools have been fully subnetted sk-private-test",
        )

    def dispatch(method, url, **kwargs):
        assert urlsplit(url).port == first["api_port"]
        if not running:
            raise httpx.ConnectError("offline")
        request = partial(client.request, method, urlsplit(url).path, **{
            k: v for k, v in kwargs.items() if k in {"json", "headers", "params"}
        })
        return anyio.from_thread.run(request)

    monkeypatch.setattr(launcher, "compose", compose)
    monkeypatch.setattr(httpx, "request", dispatch)
    monkeypatch.setattr(httpx, "get", lambda url, **kw: dispatch("GET", url, **kw))
    monkeypatch.setattr(hooks, "_httpx_dispatch", dispatch)
    def start_only(command, **kwargs):
        assert command == ["dduo-solo-founder", "start", "--project-root", str(root)]
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr("subprocess.run", start_only)

    def cli(command):
        return CliRunner().invoke(launcher.app, [command, "--project-root", str(root),
                                                *(["--yes"] if command == "init" else [])])

    def hook(fn, session, **kwargs):
        payload = {"cwd": str(root), "client": "codex", "session_id": session, **kwargs}
        output = io.StringIO()
        with monkeypatch.context() as patch:
            patch.setattr(hooks.sys, "stdin", io.StringIO(json.dumps(payload)))
            patch.setattr(hooks.sys, "stdout", output)
            fn()
        return json.loads(output.getvalue() or "{}")

    binding = hooks._binding_for_project(root, first)
    api = mcp_server.ApiEndpoint(binding.api_url, hooks._project_client(binding, "mcp", "new-chat"))
    runtime = mcp_server.MCPToolRuntime("codex", root, project_id, api, None, None, binding)
    monkeypatch.setattr(mcp_server, "current_setup_provider", lambda: "codex")
    monkeypatch.setattr(mcp_server._MEMORY_CONNECTION_CHECKS, "check",
                        lambda *a, **kw: {"ready": True, "registered": True, "requires_choice": False})

    def connection():
        return mcp_server._connection_notice("check_memory_connection", runtime, None)

    def readiness():
        status = {
            "docker": {"ready": True}, "embeddings": {"ready": True},
            "codex_hooks": {"ready": True}, "clients": {"codex": {"ready": True}},
            "project": cli_bridge.SetupService._project_status(root),
            "memory_status": cli_bridge.SetupService._memory_status(root),
        }
        with monkeypatch.context() as patch:
            patch.setattr(mcp_server, "read_setup_status", lambda _: status)
            return mcp_server.check_setup(root, "codex")

    run = anyio.to_thread.run_sync
    failed = await run(cli, "init")
    assert failed.exit_code == 1 and NETWORK_EXHAUSTED in failed.output
    assert "private-test" not in failed.output
    assert descriptor.read_bytes() == original
    network_restored = True
    started = await run(cli, "start")
    assert started.exit_code == 0, (started.output, started.exception)
    missing = await run(readiness)
    assert not missing["ready"] and missing["next_action"]["title"] == "Completa attivazione"
    assert (await run(connection))["reason"] == "project_missing"
    before = await run(hook, hooks.session_start, "offline")
    assert "Completa attivazione" in before["systemMessage"]
    assert "context-fallback" not in before["systemMessage"]
    assert client_dispatch._valid_hook_output("session-start", json.dumps(before).encode())
    assert "context-fallback" in before["hookSpecificOutput"]["additionalContext"]
    queued = await run(partial(hook, hooks.user_prompt_submit, "offline", turn_id="queued", prompt="Queue test"))
    assert "systemMessage" not in queued
    await run(partial(hook, hooks.stop, "offline", assistant_response="Offline response"))
    ledger = hooks.state_path(project_id, "codex", "offline", binding.binding_id)
    assert len(hooks.read_state(ledger)["spooled_turns"]) == 1
    for _ in range(2):
        result = await run(cli, "init")
        assert result.exit_code == 0, (result.output, result.exception)
        assert descriptor.read_bytes() == original
        checked = await run(readiness)
        assert checked["ready"] and checked["memory_state"] == "updated"

    await run(hook, hooks.session_start, "new-chat")
    assert (await run(connection))["ready"]
    memory = await run(mcp_server.call, "get_memory_status", {}, project_id, api)
    assert memory["available"] and memory["state"] == "updated"
    assert not hooks.read_state(ledger).get("spooled_turns")
    assert not hooks.read_state(ledger).get("pending_commits")
    await run(partial(hook, hooks.user_prompt_submit, "new-chat", turn_id="fresh", prompt="Read back test"))
    await run(partial(hook, hooks.stop, "new-chat", assistant_response="Fresh response"))
    await run(hook, hooks.session_start, "new-chat")
    async with db_factory() as db:
        assert list(await db.scalars(select(Project.id))) == [project_id]
        turns = list(await db.scalars(select(Turn)))
        assert len(turns) == 2 and all(turn.committed and turn.project_id == project_id for turn in turns)
        assert {turn.external_id for turn in turns} == {"queued", "fresh"}
        for turn in turns:
            response = await client.get(
                f"/projects/{project_id}/sessions/{turn.session_id}/capture-status",
                params={"client": "codex", "turn_id": turn.id},
            )
            assert response.json()["turn"]["committed"]
        fresh = next(turn for turn in turns if turn.external_id == "fresh")
        assert (fresh.user_prompt, fresh.assistant_response) == ("Read back test", "Fresh response")
        project = await db.get(Project, project_id)
        project.authority_state = "transferred"
        await db.commit()
    assert (await run(cli, "init")).exit_code == 6
    assert (await run(readiness))["ready"] is False
    assert (other / project_config.CONFIG_PATH).read_bytes() == other_config
    assert (await client.get(f"/projects/{foreign['id']}/memory-status")).status_code == 404
    assert (await client.get(f"/projects/{foreign['id']}/local-activation")).status_code == 409
    monkeypatch.setattr(main.get_settings(), "backup_project_id", foreign["id"])
    assert (await client.get(f"/projects/{foreign['id']}/local-activation")).status_code == 409


@pytest.mark.parametrize(
    ("code", "body", "reason"),
    [
        (401, {}, "authentication"),
        (403, {}, "authorization"),
        (404, {"detail": "Not Found"}, "incompatible"),
        (426, {}, "incompatible"),
        (200, {"id": "different"}, "identity_mismatch"),
        (503, {}, "api_unavailable"),
    ],
)
def test_access_failure_never_offers_registration(tmp_path, monkeypatch, code, body, reason):
    monkeypatch.setattr(project_config, "is_git_worktree", lambda _: False)
    prepare_local_project(tmp_path)

    def get(url, **kwargs):
        if url.endswith("/health"):
            return httpx.Response(200, json={"service": "dduo-solo-founder", "status": "ok"})
        assert url.endswith("/identity")
        return httpx.Response(code, json=body, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", get)
    project = cli_bridge.SetupService._project_status(tmp_path)
    assert project["blocked"] and project["reason"] == reason
    monkeypatch.setattr(launcher, "get_setup_status", lambda _: {"project": project})
    monkeypatch.setattr(launcher, "require_docker", lambda: pytest.fail("unexpected activation"))
    result = launcher.start_local_setup(tmp_path)
    assert not result["opened"]
    assert not mcp_server._setup_check(result["status"], None)["ready"]


def test_local_status_unknown_cannot_be_masked_by_connected_client():
    status = {
        "docker": {"ready": True}, "embeddings": {"ready": True},
        "codex_hooks": {"ready": True}, "clients": {"codex": {"ready": True}},
        "project": {"ready": True}, "memory_status": {"available": False, "state": "unknown"},
    }
    check = mcp_server._setup_check(status, "codex")
    assert not check["ready"] and check["next_action"]["id"] == "memory_unavailable"


def test_legacy_rebuild_requires_matching_compose_port(monkeypatch):
    context = {"id": "p1", "api_port": 8765}
    response = httpx.Response(404, json={"detail": "Not Found"}, request=httpx.Request("GET", "http://test"))
    monkeypatch.setattr(launcher, "_api_healthy", lambda _: True)
    monkeypatch.setattr(launcher, "_api_request", lambda *a, **k: response.raise_for_status())
    endpoint = "127.0.0.1:8766"

    def port(project, *args, **kwargs):
        assert project == context and args == ("port", "api", "8000")
        return SimpleNamespace(returncode=0, stdout=endpoint)

    monkeypatch.setattr(launcher, "compose", port)
    with pytest.raises(ValueError):
        launcher._resume_local_stack(context)
    endpoint = "127.0.0.1:8765"
    assert not launcher._resume_local_stack(context)


def test_codex_notice_resets_only_after_recovery(tmp_path):
    path = tmp_path / "session.json"
    first = hooks._fallback_warning(path, "project_missing")
    assert first["systemMessage"].startswith("La memoria")
    assert not hooks._fallback_warning(path, "project_missing")
    assert hooks._fallback_warning(path, "client_upgrade_required") != first
    assert not hooks._fallback_warning(path, None)
    assert hooks._fallback_warning(path, "project_missing") == first
