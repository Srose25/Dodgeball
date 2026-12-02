# Sprint 2 Instructions — GitHub Pages Frontend and LAN Backend

## Sprint objective

Prepare the Dodgeball project so the browser client can be hosted on GitHub Pages while the authoritative Python game server runs separately on a LAN-reachable host.

The final architecture is:

```text
GitHub Pages frontend (HTTPS)
            |
            | secure WebSocket connection (WSS)
            v
Separate Python authoritative game server
```

GitHub Pages is static hosting. It must host the HTML, CSS, and JavaScript only; it cannot run the Python server or the WebSocket runtime.

## Scope

### In scope

- Publishable GitHub Pages frontend assets.
- Configurable WebSocket server URL in the browser client.
- Repository-site-compatible relative asset paths.
- Separate backend launch and connection documentation.
- HTTPS/WSS deployment design for the backend.
- Automated tests for URL configuration, asset paths, and protocol behavior.
- Manual user approval of the hosted frontend and live multiplayer flow.

### Out of scope unless separately approved

- Public matchmaking.
- Authentication or accounts.
- Persistence, reconnect slots, spectators, or host migration.
- Mobile layout redesign.
- New gameplay rules or physics tuning.
- Replacing the authoritative Python simulation.

## Coordinator instructions

The coordinator must assign work to the Architect, Engineer, and QA roles using the existing task-set conventions. Keep frontend hosting, backend hosting, and gameplay authority as separate concerns.

Before implementation, record any changed architecture decision in the project documents. Do not assume that GitHub Pages can serve `/ws` or execute Python.

The coordinator must pause for user approval at the manual deployment gate described below. Automated tests are evidence, but they do not replace the user's live browser approval.

## Architect tasks

### AR2-001 — Define the deployment boundary

Document that:

- GitHub Pages serves static frontend files.
- The Python process owns lobby, simulation, validation, turns, physics, scoring, and results.
- The browser connects to a separately configured WebSocket endpoint.
- HTTPS GitHub Pages requires a secure `wss://` backend endpoint for normal browser use.

Update the architecture and networking documents if the final backend exposure method differs from the current LAN/tunnel proposal.

### AR2-002 — Define client configuration

Choose and document one configuration method:

- a build-time or source constant;
- a runtime configuration file; or
- a URL/query-parameter override for testing.

The configuration must make the WebSocket endpoint explicit and must not silently derive it from the GitHub Pages hostname.

### AR2-003 — Define the GitHub Pages URL layout

Confirm whether the project is published as a user/organization site or a repository site. Ensure the frontend works under a repository prefix such as:

```text
https://username.github.io/dodgeball-project/
```

Record the expected asset paths and deployment source.

## Engineer tasks

### EN2-001 — Make frontend assets GitHub Pages compatible

- Change root-relative asset references such as `/client.js` and `/styles.css` to repository-safe relative references where appropriate.
- Ensure ES module imports resolve after publication.
- Preserve the current lobby/setup/game/result screen behavior.
- Do not move gameplay authority into JavaScript.

### EN2-002 — Make the WebSocket endpoint configurable

Update `client/client.js` so it connects to the configured backend endpoint instead of always using `location.host`.

Requirements:

- Use `wss://` for an HTTPS GitHub Pages deployment.
- Keep a simple local-development option for the current same-process server.
- Display a useful connection error when the endpoint is missing or unreachable.
- Do not expose or accept client-supplied authoritative gameplay state.

### EN2-003 — Keep backend static serving optional

The Python server must continue to support local development, but the game protocol must work when the browser assets come from GitHub Pages and only the WebSocket connection goes to Python.

Verify that the server handles:

- hello handshake;
- lobby creation and joining;
- setup/configuration/readiness;
- active gameplay snapshots;
- command rejection;
- host disconnect.

### EN2-004 — Add deployment documentation

Document:

- local launch commands;
- how to identify the backend address;
- how the backend obtains HTTPS/WSS support;
- what URL is placed into the frontend configuration;
- firewall/router/tunnel requirements;
- how to stop the server safely.

Do not document `0.0.0.0` as a browser URL.

### EN2-005 — Address known gameplay blockers found during the repository review

Before claiming the hosted version is complete, investigate and either fix or explicitly defer:

- the server path never creating a gameplay ball, despite the browser and protocol supporting balls;
- the mismatch between the documented score recipient and the implementation of ball-contact scoring;
- incomplete closure of remaining connections after host disconnect.

Any deferral must be recorded with its user impact and a follow-up task.

## QA tasks

### QA2-001 — Automated frontend deployment checks

Add tests that verify:

- all published asset references resolve;
- repository-prefix paths do not point to the domain root;
- the configured WebSocket endpoint is used;
- local development configuration remains available;
- the client still gates gameplay on authoritative `active_turn`.

### QA2-002 — Automated protocol/server regression checks

Retain and extend the existing checks for:

- hello-first ordering;
- malformed and oversized messages;
- duplicate/stale sequences;
- lobby/setup readiness;
- host-only configuration and start;
- late joins;
- host disconnect;
- snapshot ordering and phase routing.

### QA2-003 — Manual user approval checklist

Prepare a checklist for the user, not an autonomous QA sign-off. It must include:

1. Open the GitHub Pages URL in Chrome.
2. Confirm all CSS and JavaScript assets load.
3. Confirm the browser attempts the configured WSS endpoint.
4. Create a lobby from the host client.
5. Join from a second LAN-reachable client.
6. Verify the shared roster, join code, configuration, and readiness state.
7. Start a valid match only after readiness requirements are satisfied.
8. Verify stage, player colors, timer, HUD, movement, and attack behavior.
9. Verify invalid/out-of-turn commands are rejected without mutation.
10. Verify host disconnect behavior.

The user must record the actual GitHub Pages URL, backend endpoint, browser console result, WebSocket status, and any server error before approval.

## Required acceptance criteria

- GitHub Pages loads the complete frontend without 404 asset errors.
- The client does not attempt to connect to the GitHub Pages hostname unless that is intentionally the configured backend.
- A secure WSS connection reaches the Python server.
- At least one host and one guest can complete lobby and setup flow.
- The game remains in setup until the authoritative server enters `ACTIVE_TURN`.
- Gameplay snapshots render without the browser becoming authoritative.
- Automated tests pass.
- The user completes and approves the manual hosted-LAN checklist.

## Verification commands

Run from the project root:

```powershell
py -m pip install -r requirements.txt
py -m unittest discover -s tests -p "test_*.py" -v
py -m compileall -q client server shared simulation tests
```

Use the current local server for development:

```powershell
py -m server.main
```

The local server's printed LAN address is for local development. A GitHub Pages deployment additionally requires a browser-reachable HTTPS/WSS backend endpoint.

## Sprint stopping point

Stop after automated verification and before declaring the sprint complete. Ask the user to perform the manual GitHub Pages plus LAN test and record approval or defects in a new user-testing document under `documents/User Testing/`.

The sprint is complete only when the user has approved the live hosted flow or has explicitly accepted documented limitations.
