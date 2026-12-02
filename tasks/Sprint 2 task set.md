# Sprint 2 Task Set — GitHub Pages Frontend and LAN Backend

## Scope

Prepare the browser client for repository-site GitHub Pages hosting while keeping the Python server authoritative and separately reachable over LAN or secure WSS infrastructure.

## Agreed architecture decisions

- Publish the contents of `client/` at the repository-site root, with no root-relative asset references.
- Use runtime `client/config.js` for an explicit WebSocket endpoint, with a query override for testing.
- Permit same-origin `ws://` fallback only for documented local HTTP origins.
- Require configured `wss://` for an HTTPS GitHub Pages frontend.
- Keep TLS termination outside the Python simulation/server process.
- Spawn a deterministic `ball-1` during authoritative match start.
- Close all remaining sockets after broadcasting `host_disconnected`.
- Defer the conflicting score-recipient/starting-score rule; record its user impact and follow-up decision without silently changing gameplay semantics.

## Architect tasks

### AR2-001 — Record deployment boundary

- Update architecture/networking documents with the GitHub Pages/static frontend and separate Python/WSS backend boundary.
- Document repository-site URL shape, local/LAN/WSS addresses, and the fact that `0.0.0.0` is never a browser URL.

### AR2-002 — Record frontend configuration contract

- Document `client/config.js`, query override behavior, local fallback restrictions, hosted missing-config behavior, and WSS requirements.

## Engineer tasks

### EN2-001 — Make assets repository-site compatible

- Convert root-relative script/style references to relative references.
- Preserve module imports and current lobby/setup/game/result behavior.

### EN2-002 — Configure the backend endpoint

- Add runtime WebSocket endpoint configuration.
- Support `wss://` for hosted HTTPS and local `ws://` fallback for local development.
- Show actionable errors for missing or unreachable hosted configuration.

### EN2-003 — Preserve local backend support

- Keep same-process static serving and local WebSocket behavior working.
- Verify hello, lobby, setup, active snapshots, rejection, and host disconnect behavior.

### EN2-004 — Document deployment

- Add local launch, LAN, GitHub Pages, WSS/reverse-proxy or tunnel, firewall, and shutdown guidance.

### EN2-005 — Fix or explicitly defer gameplay blockers

- Create a deterministic gameplay ball during match start.
- Close all remaining connections after host disconnect and remove the lobby cleanly.
- Document the score-recipient/starting-score conflict as deferred, including user impact and follow-up decision required.

## QA tasks

### QA2-001 — Add frontend deployment checks

- Test repository-prefix-safe assets, explicit endpoint configuration, local fallback, hosted WSS rules, and active-phase input gating.

### QA2-002 — Extend backend/gameplay regression checks

- Test protocol/lobby regressions, ball creation, ball presence in the first active snapshot, host-disconnect closure, and no post-disconnect mutation.

### QA2-003 — Prepare manual hosted approval checklist

- Capture GitHub Pages URL, backend endpoint, browser console, asset responses, WebSocket `101`, host/guest setup, gameplay, invalid commands, ball behavior, scoring limitation, and host disconnect.

## Sprint 2 gate

Stop after automated verification. The user must manually test and approve the hosted frontend plus LAN/WSS backend flow before Sprint 2 is complete.
