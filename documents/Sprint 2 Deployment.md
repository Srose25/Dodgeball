# Sprint 2 Deployment Guide

Manual testing and approval checklists are maintained in the single
authoritative document:

[Manual Testing and Gate Checklists.md](Manual%20Testing%20and%20Gate%20Checklists.md)

## Architecture boundary

GitHub Pages serves only the contents of `client/`. The Python process remains
the authoritative owner of the lobby, validation, simulation, turns, physics,
balls, scoring, and results. The browser sends intents and renders snapshots.

GitHub Pages uses a repository-site URL such as:

```text
https://USERNAME.github.io/dodgeball-project/
```

All frontend assets are relative to that page. The browser must connect to a
separately configured backend WebSocket endpoint.

## Local development

Install dependencies and start the same-process server:

```powershell
py -m pip install -r requirements.txt
py -m server.main
```

Open the printed `localhost` URL on the host computer. For another LAN client,
use the printed LAN IPv4 URL. `0.0.0.0` is only a bind address and must never be
entered into a browser.

The local fallback is allowed only for an HTTP page served by the local Python
server, including `localhost`, loopback, or the host's LAN IPv4 address. The
frontend does not infer a backend for an HTTPS GitHub Pages hostname.

## GitHub Pages configuration

Set `BACKEND_WS_URL` in `client/config.js` to the complete backend endpoint,
for example:

```javascript
export const BACKEND_WS_URL = "wss://games.example.test/ws";
```

For temporary testing, the same value may be supplied explicitly with a query
override:

```text
https://USERNAME.github.io/dodgeball-project/?ws=wss%3A%2F%2Fgames.example.test%2Fws
```

An HTTPS GitHub Pages page requires `wss://`. A plain `ws://` LAN endpoint is
not a valid normal production configuration for an HTTPS page.

## Backend HTTPS/WSS requirements

The Python server currently provides local HTTP and WebSocket support. TLS
termination must be provided outside the simulation process by an approved
reverse proxy, tunnel, or hosted gateway. That infrastructure must:

- terminate HTTPS/WSS;
- forward WebSocket upgrades to the Python server;
- expose a browser-reachable hostname and port;
- allow the required firewall/router traffic;
- preserve the `/ws` path.

Public matchmaking, authentication, persistence, reconnects, and host
migration remain out of scope.

## Shutdown

Stop the local server with `Ctrl+C`. On host disconnect, the server broadcasts
`host_disconnected`, closes remaining client sockets, stops the lobby runtime,
and removes the lobby from its registry.

## Deferred scoring clarification

The current gameplay scoring implementation is intentionally unchanged. Project
materials conflict about whether a ball-contact score belongs to the player hit
or the player responsible for the hit, and whether starting score is a pool or
an accumulated round value. This is deferred pending an explicit user decision.

User impact: the displayed score and winner behavior may not match the intended
final scoring design even though the current deterministic implementation and
tests remain stable.

Follow-up: approve the score recipient and starting-score model, then update the
architecture decision record, simulation rule, protocol wording, and regression
tests together.

## Sprint 2 manual gate

Automated checks do not validate live GitHub Pages, HTTPS/WSS termination, or
LAN routing. Complete the consolidated manual checklist and record the actual
GitHub Pages URL, backend WSS endpoint, browser asset responses, WebSocket `101`
status, host/guest flow, ball visibility, and host-disconnect result before
declaring Sprint 2 complete.
