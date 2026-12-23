"""The bridge inside a real Godot must accept a new client after the previous one left.

Runs its own Godot on a free port, so a bridge already running on 9080 is not touched.
Skipped where Godot is not installed.
"""

import json
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import pytest

from godot_mcp.services.godot_bridge import find_godot

ROOT = Path(__file__).resolve().parent.parent
BRIDGE_GD = ROOT / "src" / "godot_mcp" / "bridge" / "mcp_bridge.gd"

PROJECT = """[application]
config/name="Bridge reconnect test"
config/features=PackedStringArray("4.0")
run/main_scene="res://main.tscn"
"""
SCENE = """[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://mcp_bridge.gd" id="1"]

[node name="Bridge" type="Node"]
script = ExtResource("1")
"""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def bridge_port(tmp_path):
    godot = find_godot()
    if not godot:
        pytest.skip("Godot is not installed")

    port = _free_port()
    source = BRIDGE_GD.read_text(encoding="utf-8")
    assert "var _port := 9080" in source
    (tmp_path / "mcp_bridge.gd").write_text(
        source.replace("var _port := 9080", f"var _port := {port}"), encoding="utf-8"
    )
    (tmp_path / "project.godot").write_text(PROJECT, encoding="utf-8")
    (tmp_path / "main.tscn").write_text(SCENE, encoding="utf-8")

    env = {k: v for k, v in os.environ.items() if k != "GODOT_BRIDGE_BIND"}
    log_path = tmp_path / "godot.log"
    with log_path.open("w") as log:
        proc = subprocess.Popen(
            [godot, "--path", str(tmp_path), "--headless"],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    try:
        deadline = time.monotonic() + 20
        while "listening on" not in log_path.read_text(encoding="utf-8", errors="replace"):
            assert proc.poll() is None and time.monotonic() < deadline, log_path.read_text(errors="replace")
            time.sleep(0.1)
        yield port
    finally:
        proc.kill()
        proc.wait(timeout=10)
        shutil.rmtree(tmp_path / ".godot", ignore_errors=True)


def _handshake(sock: socket.socket) -> dict:
    with sock.makefile("r", encoding="utf-8") as lines:
        return json.loads(lines.readline())


def _connect(port: int) -> socket.socket:
    return socket.create_connection(("127.0.0.1", port), timeout=5)


def test_new_client_is_served_after_the_previous_one_left(bridge_port):
    for _ in range(3):
        with _connect(bridge_port) as client:
            assert _handshake(client)["type"] == "handshake"


def test_waiting_client_is_served_once_the_active_one_leaves(bridge_port):
    first = _connect(bridge_port)
    assert _handshake(first)["type"] == "handshake"
    with _connect(bridge_port) as second:
        second.settimeout(1)
        with pytest.raises(TimeoutError):
            second.recv(1)
        first.close()
        second.settimeout(5)
        assert _handshake(second)["type"] == "handshake"
