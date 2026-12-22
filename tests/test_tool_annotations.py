"""MCP clients may run read-only tools without asking, so the flag must be true (fleet BUG-114).

A tool counts as read-only only if none of its operations changes anything.
Add a tool here after checking every operation it has.
"""

from godot_mcp.server import mcp

READ_ONLY_TOOLS = {
    "ai_describe_artifact",
    "artifact_get",
    "artifact_list",
    "artifact_list_backups",
    "artifact_search",
    "design_game",
    "fleet_exchange_status",
    "fleet_worldlabs_get_world",
    "godot_headless_verify",
    "godot_help",
    "godot_inspect_resource",
    "godot_list_vrm",
    "godot_read_node",
    "godot_read_scene_tree",
    "godot_state_digest",
    "godot_status",
    "godot_validate_meshes",
    "itch_latest_version",
    "itch_push_preview",
    "itch_status",
    "mcpb_inspect",
    "prefab_list",
    "prompt_list",
    "show_fleet_status_card",
    "show_godot_status_card",
    "show_itch_status_card",
    "show_profile_card",
    "show_read_node_card",
    "show_state_digest_card",
    "show_steam_status_card",
    "show_validate_meshes_card",
    "show_workflows_card",
    "steam_checklist",
    "steam_monetization_guide",
    "steam_status",
    "vbot_bridge_status",
    "vbot_poll_actions",
    "workflow_list",
}
# itch_ops and steam_ops publish builds, bridge_call_tool runs any tool on another server
DESTRUCTIVE_TOOLS = {"itch_ops", "steam_ops", "bridge_call_tool"}


async def test_only_checked_tools_are_flagged_read_only():
    tools = await mcp.list_tools()
    flagged = {t.name for t in tools if t.annotations and t.annotations.readOnlyHint}
    assert flagged == READ_ONLY_TOOLS


async def test_tools_that_publish_or_call_servers_are_flagged_destructive():
    tools = {t.name: t for t in await mcp.list_tools()}
    for name in DESTRUCTIVE_TOOLS:
        assert tools[name].annotations.destructiveHint is True, name
