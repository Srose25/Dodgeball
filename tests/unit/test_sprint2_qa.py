"""Sprint 2 QA2-001 through QA2-003 regression checks.

These tests deliberately exercise the deployment and lifecycle contracts at the
frontend/source and transport-free server boundaries.  They do not modify
production code or replace the required hosted manual approval.
"""

import asyncio
from pathlib import Path
import re
import unittest

from server.lobby import PlayerSession
from server.transport import GameServer
from simulation.phases import GamePhase


ROOT = Path(__file__).parents[2]
CLIENT = ROOT / "client"


def record_messages(messages: list[dict]):
    """Return an async sender that records protocol messages."""

    async def send(message: dict) -> None:
        messages.append(message)

    return send


class Sprint2FrontendDeploymentTests(unittest.TestCase):
    """Verify GitHub Pages and backend endpoint contracts in published assets."""

    def test_repository_prefix_assets_are_not_domain_root_relative(self) -> None:
        """A repository site must resolve assets below its project prefix."""

        html = (CLIENT / "index.html").read_text(encoding="utf-8")
        references = re.findall(r'(?:href|src)="([^"#?]+)"', html)
        self.assertTrue(references)
        self.assertTrue(
            all(not reference.startswith("/") for reference in references),
            f"root-relative asset reference breaks repository sites: {references}",
        )

    def test_backend_endpoint_is_explicit_and_not_location_host_derived(self) -> None:
        """Hosted clients must target configured backend infrastructure."""

        script = (CLIENT / "client.js").read_text(encoding="utf-8")
        config = (CLIENT / "config.js").read_text(encoding="utf-8")
        self.assertRegex(
            script + config,
            r"(?:BACKEND|WEBSOCKET|WS)_URL|backend(?:Url|URL)|websocket(?:Url|URL)",
            "client.js has no explicit backend WebSocket configuration",
        )
        self.assertNotIn("${p}://${location.host}/ws", script)

    def test_local_fallback_and_hosted_wss_rules_are_visible(self) -> None:
        """The source must retain local development while supporting hosted WSS."""

        script = (CLIENT / "client.js").read_text(encoding="utf-8")
        config = (CLIENT / "config.js").read_text(encoding="utf-8")
        self.assertIn("localhost", config, "local development fallback is undocumented")
        self.assertIn("wss://", config, "hosted HTTPS deployment has no explicit WSS rule")
        self.assertRegex(
            config,
            r"https:.*wss|wss.*https|protocol.*wss|wss://host/ws",
            "WSS is not tied to the HTTPS hosted deployment rule",
        )

    def test_client_still_gates_gameplay_on_authoritative_active_phase(self) -> None:
        """Deployment configuration must not weaken the active-turn gate."""

        script = (CLIENT / "client.js").read_text(encoding="utf-8")
        self.assertRegex(script, r"authoritativePhase.{0,100}active_turn")
        self.assertRegex(script, r"gameplayKey.{0,260}authoritativePhase")


class Sprint2ServerLifecycleTests(unittest.TestCase):
    """Verify balls, disconnect cleanup, and post-disconnect immutability."""

    async def make_started_match(self):
        """Create a ready two-player match through the server boundary."""

        server = GameServer()
        host_messages: list[dict] = []
        guest_messages: list[dict] = []
        host = PlayerSession("c1", "temp", "Host", send=record_messages(host_messages))
        guest = PlayerSession("c2", "temp", "Guest", send=record_messages(guest_messages))
        await server.create_lobby(host, {"request_id": "create-1"})
        code = next(iter(server.lobbies))
        await server.join_lobby(guest, {"request_id": "join-1", "join_code": code})
        await server.host_config(host, {"request_id": "config-1", "rounds": 1, "turn_seconds": 30})
        await server.ready(host, {"request_id": "ready-host", "ready": True})
        await server.ready(guest, {"request_id": "ready-guest", "ready": True})
        await server.start_match(host, {"request_id": "start-1"})
        return server, host, guest, code, host_messages, guest_messages

    def test_first_active_snapshot_contains_a_gameplay_ball(self) -> None:
        """A normal match start must expose at least one authoritative ball."""

        async def scenario() -> None:
            server, host, guest, _code, host_messages, _guest_messages = await self.make_started_match()
            snapshot = next(
                message for message in reversed(host_messages) if message["type"] == "state_snapshot"
            )
            self.assertEqual(snapshot["phase"], GamePhase.ACTIVE_TURN.value)
            self.assertTrue(snapshot["balls"], "first active snapshot contains no gameplay ball")
            await server.disconnect(host)
            await server.disconnect(guest)

        asyncio.run(scenario())

    def test_host_disconnect_cleans_lobby_and_remaining_socket_sessions(self) -> None:
        """Host termination must not leave a live lobby or guest transport behind."""

        async def scenario() -> None:
            server, host, guest, code, _host_messages, guest_messages = await self.make_started_match()
            await server.disconnect(host)
            self.assertFalse(guest.connected)
            self.assertNotIn(guest.connection_id, server.sessions)
            self.assertNotIn(code, server.lobbies)
            self.assertIn(
                "host_disconnected",
                [message["type"] for message in guest_messages],
            )
            await server.disconnect(guest)

        asyncio.run(scenario())

    def test_no_post_disconnect_command_mutates_authoritative_state(self) -> None:
        """After host loss, gameplay commands cannot advance or mutate the match."""

        async def scenario() -> None:
            server, host, guest, _code, _host_messages, guest_messages = await self.make_started_match()
            lobby = host.lobby
            before = lobby.simulation.snapshot()
            await server.disconnect(host)
            after_disconnect = lobby.simulation.snapshot()
            await server.handle_message(
                guest,
                {"version": 1, "type": "move_start", "seq": 1, "direction": "right"},
            )
            lobby.tick_once()
            after_command = lobby.simulation.snapshot()
            self.assertEqual(after_disconnect.phase, GamePhase.HOST_DISCONNECTED)
            self.assertEqual(after_command.phase, after_disconnect.phase)
            self.assertEqual(after_command.player_positions_x, after_disconnect.player_positions_x)
            self.assertEqual(after_command.player_positions_y, after_disconnect.player_positions_y)
            self.assertEqual(after_command.player_velocities_x, after_disconnect.player_velocities_x)
            self.assertEqual(after_command.last_attack_hits, after_disconnect.last_attack_hits)
            self.assertNotEqual(before.phase, GamePhase.HOST_DISCONNECTED)
            self.assertTrue(
                any(message["type"] == "command_rejected" for message in guest_messages)
                or not guest.connected,
            )
            await server.disconnect(guest)

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
