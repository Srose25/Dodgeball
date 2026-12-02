# Sprint 2 Architecture Decision Record

Status: Approved for documentation and implementation planning. Implementation code is intentionally unchanged by this record.

This record supplements `Architecture Proposal.md`, `Networking Proposal.md`, and `tasks/Sprint 2 task set.md`.

## Deployment boundary

GitHub Pages hosts only the static browser frontend. The published artifact is the contents of `client/`, placed at the repository-site root under a URL such as:

```text
https://username.github.io/dodgeball-project/
```

GitHub Pages cannot run Python or provide `/ws`. The Python process remains a separate authoritative backend for lobby state, simulation, validation, physics, scoring, turns, and results.

The frontend must use repository-safe relative asset paths. `client.js`, `styles.css`, and module imports must not begin with `/`, because that would target the domain root instead of the repository-site path.

## Runtime backend configuration

The browser will use a runtime `client/config.js` contract:

```javascript
window.DODGEBALL_CONFIG = {
  websocketUrl: "wss://backend.example.com/ws"
};
```

An optional `?ws=` query-string endpoint override is permitted for testing. The client may fall back to same-origin `ws://` only for documented local HTTP origins such as `localhost`, `127.0.0.1`, or an explicitly documented LAN URL. It must not infer a backend from the GitHub Pages hostname.

If an HTTPS GitHub Pages page has no configured backend endpoint, the client must show an actionable configuration error rather than attempting an insecure or incorrect connection.

## Local and hosted transport

Local development uses plain WebSockets:

```text
http://localhost:8765/       -> ws://localhost:8765/ws
http://<lan-ip>:8765/        -> ws://<lan-ip>:8765/ws
```

The hosted repository site is HTTPS and therefore requires a trusted secure WebSocket endpoint:

```text
https://username.github.io/dodgeball-project/
    -> wss://backend.example.com/ws
```

TLS termination is outside the Python simulation/server process. A reverse proxy or tunnel may terminate TLS and forward to the local Python WebSocket server. Deployment documentation must describe the certificate, firewall, forwarding, shutdown, and expected `101 Switching Protocols` result.

`0.0.0.0` is a server bind address only. It must never be presented as a browser URL.

## Gameplay blocker decisions

### Deterministic gameplay ball

The authoritative match-start transition must create `ball-1` before the first active snapshot. Its spawn position and initial velocity are centralized configuration, it must be inside the stage and non-overlapping with players, and returning to setup must clear it. All clients must receive the same ball ID and transform.

### Score-recipient conflict deferred

The requirements conflict on scoring semantics. One document says a ball deducts points from the player hit; another describes awarding score to an attacking/source player. A ball currently has no owner/source player, and a zero starting score cannot support nonnegative deductions.

This conflict is deferred rather than silently resolved. The required follow-up decision is:

- the positive starting-score value; and
- confirmation of whether the highest remaining score remains the round-winning rule.

The recommended model is victim-centric: damage and remaining score are separate fields, a ball contact changes the victim's damage and remaining nonnegative score, and the highest remaining score wins. Sprint 2 must document the limitation and must not claim scoring semantics are complete until this decision is recorded.

### Host-disconnect closure

Host disconnect is terminal. The server must transition to `HOST_DISCONNECTED`, send the terminal event, stop accepting commands, flush the event, explicitly close every remaining WebSocket, stop the lobby task, remove the lobby from registries, and make cleanup idempotent. No post-disconnect snapshot or command mutation is permitted.

## Engineer acceptance criteria

- The frontend artifact works under a repository prefix.
- Runtime backend configuration is explicit and query-testable.
- Local `ws://` and hosted `wss://` behavior follow this record.
- Missing hosted configuration produces a visible error.
- A valid match-start path produces deterministic `ball-1` in the first active snapshot.
- Host disconnect closes all remaining connections after delivering `host_disconnected`.
- The score-recipient conflict is documented and not silently changed.

## QA acceptance criteria

- GitHub Pages asset requests return successfully without domain-root paths.
- The configured WSS endpoint receives a successful upgrade.
- Local WS fallback still works.
- Host and guest complete lobby/setup and see the same ball in active gameplay.
- Ball spawn is contained and non-overlapping.
- Host disconnect produces the terminal event and bounded-time connection closure.
- QA records the scoring limitation and does not sign off the unresolved recipient/starting-score rule.

## Remaining manual gate

After automated verification, the user must manually approve the hosted flow. The user-testing record must include the GitHub Pages URL, backend WSS URL, browser console and asset results, WebSocket upgrade status, host/guest setup, first active snapshot with ball, invalid-command behavior, scoring limitation, and host-disconnect closure.

Sprint 2 is not complete until that manual hosted frontend plus LAN/WSS test is approved or its limitations are explicitly accepted.
