# User Testing 3 — Sprint 2 Hosted Frontend and LAN Backend

This record is for the required manual GitHub Pages plus separate Python
backend approval gate. Complete it after deploying the frontend and exposing
the backend through a browser-reachable WebSocket endpoint.

## Test environment

- GitHub Pages URL: ______________________________________________
- Repository/site prefix: ________________________________________
- Backend WebSocket URL: _________________________________________
- Browser and version: ___________________________________________
- Operating system: ______________________________________________
- Backend host and LAN address: __________________________________
- Test date: _____________________________________________________

## Automated evidence

- [ ] `py -m unittest discover -s tests -p "test_*.py" -v` passes.
- [ ] `py -m compileall -q client server shared simulation tests` passes.
- Test output or link to output: _________________________________

## Hosted asset and connection checks

- [ ] GitHub Pages opens at the repository-prefixed URL.
- [ ] `index.html`, CSS, and JavaScript modules return HTTP 200.
- [ ] No domain-root asset requests such as `/client.js` appear.
- [ ] Browser console has no module, MIME, or 404 errors.
- [ ] The hosted page uses the configured backend hostname, not the Pages hostname.
- [ ] The WebSocket request uses `wss://` and receives HTTP `101`.
- [ ] Missing or unreachable endpoint configuration shows a useful error.

Evidence, screenshots, or notes:

______________________________________________________________________________

## Host and guest flow

- [ ] Host creates a lobby.
- [ ] Guest joins from a second LAN-reachable browser session.
- [ ] Both clients show the same join code, roster, count, configuration, and readiness.
- [ ] Guest cannot configure or start the match.
- [ ] Start is blocked until the required players are ready.
- [ ] Both clients remain in setup until the authoritative `active_turn` state.

Notes:

______________________________________________________________________________

## Gameplay and ball checks

- [ ] First active snapshot contains `ball-1` (or another non-empty ball list).
- [ ] Stage, players, ball, timer, round, and active-player indicator render.
- [ ] Active-player movement and attack work.
- [ ] Inactive-player commands are rejected without state mutation.
- [ ] Ball motion and boundary behavior are visible or confirmed in snapshots.
- [ ] Round and match result behavior remains consistent with the current implementation.

Scoring note: the score recipient and starting-score model remain explicitly
deferred because the project documents contain conflicting requirements. Record
any observed behavior here without treating it as a Sprint 2 defect unless the
user approves a scoring decision.

Gameplay evidence or notes:

______________________________________________________________________________

## Host-disconnect checks

- [ ] Host disconnects while a guest is connected.
- [ ] Guest receives the terminal host-disconnect indication.
- [ ] Guest socket closes or enters the documented terminal state.
- [ ] Lobby and tick activity stop; the lobby cannot be reused.
- [ ] Further commands do not mutate authoritative state.

Notes:

______________________________________________________________________________

## Questions during testing

1. Did the hosted page load every asset without a 404, MIME, or module error?
2. Did the browser connect to the intended `wss://` backend and receive `101`?
3. Did the host and guest see matching setup and active snapshots?
4. Was `ball-1` present in the first active snapshot and visible in the game?
5. What score behavior did you observe on ball contact, and does it match the
   intended final rule?
6. After host disconnect, did the guest terminate cleanly and did the server
   stop mutating the match?

## Final disposition

- [ ] Approved for Sprint 2.
- [ ] Approved with documented limitations.
- [ ] Not approved; defects are recorded below.

Defect IDs, severity, and notes:

______________________________________________________________________________

User approval/name: ___________________________  Date: ______________________
