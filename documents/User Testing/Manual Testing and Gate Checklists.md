# Manual Testing and Gate Checklists

This is the single authoritative checklist for manual approval of the current
Dodgeball version. It combines the LAN/static regression, U2 lobby/setup,
Sprint 2 hosted deployment, and Sprint 2 deployment-gate checks.

Record results here rather than in the older QA or Sprint 2 documents.

## Test record

- Tester: _________________________________________________________________
- Test date: _____________________________________________________________
- Browser and version: __________________________________________________
- Operating system: _____________________________________________________
- Host computer/LAN IPv4: ________________________________________________
- Local server URL: _____________________________________________________
- GitHub Pages URL, if testing hosted deployment: _________________________
- Backend WebSocket endpoint: ____________________________________________
- Backend transport: `ws://` / `wss://` (explain): ________________________

## Automated release evidence

- [x] Dependencies installed with the same interpreter used to launch the server:
  `py -m pip install -r requirements.txt`
- [x] Dependency visibility confirmed:
  `py -m pip show websockets`
- [x] Full test suite passes:
  `py -m unittest discover -s tests -p "test_*.py" -v`
- [x] Compilation passes:
  `py -m compileall -q client server shared simulation tests`
- [x] Test output is attached or copied into the testing record.
- [x] Any failing test has a defect ID and disposition.


**Clarification:** Run both commands from the project root, the folder that
contains `tests`, `client`, `server`, and `simulation`. A successful discovery
run must end with output similar to `Ran 73 tests` followed by `OK`; `Ran 0
tests` is not a pass and usually means the command was run from the wrong
folder or the test path was changed. Compilation is intentionally quiet when
successful and does not create a report artifact. To make the result explicit
in PowerShell, run:

```powershell
py -m compileall -q client server shared simulation tests
if ($LASTEXITCODE -eq 0) { "PASS: compilation completed" } else { "FAIL: compilation failed" }
```

The final checklist item should be marked only after the test command reports a
non-zero test count, the compilation command reports `PASS`, and the output is
copied into this document or saved alongside it.

## Local server and LAN preflight

- [x] Server starts with `py -m server.main`.
- [x] Startup output and selected port are recorded.
- [x] The actual LAN IPv4 address is identified.
- [x] Clients use `http://<LAN-IP>:<port>/`, never `http://0.0.0.0:<port>/`.
- [x] Firewall prompts, exceptions, and connection/disconnection logs are recorded.
- [x] One host Chrome session and one guest Chrome session are available.

**Notes:** The only test that didn't pass was due to a lack of specificity. I need to know where the "logs" are recorded in order to test them. If the logs are meant to display on the website only then it should pass.

**Clarification:** The logs are not displayed on the website. They are printed
in the terminal window running `py -m server.main`; browser-side evidence is in
Chrome DevTools Console and Network. For this item, keep the server terminal
visible, perform one host connection, one guest connection, one lobby join, and
one disconnect, then record the relevant terminal lines or state that no
exception occurred. If the terminal has no connection/disconnection lines,
that is a logging limitation to record, not a reason to search the webpage.

**Further Notes:** When testing the host and client versions of the link there are no terminal lines that log Firewall, exception, and connection/disconnection activity.

**Team disposition:** This is an observability limitation, not a website-log
location issue. The current server prints startup information and some error or
normal-close messages, but it does not print a dedicated firewall, successful
connection, lobby-join, or cleanup summary. Leave the checkbox open unless the
available terminal output and DevTools connection events are recorded as an
explicit limitation, or the server logging is improved in a later task.

## Static asset checks

For a local LAN URL, use Chrome DevTools Network with Preserve log enabled.
For GitHub Pages, verify the repository-prefixed URL and its module requests.

- [x] `GET /` returns `200` with `text/html`.
- [x] `index.html` loads at the hosted repository-prefixed URL, if applicable.
- [x] `client.js` returns `200` with a JavaScript content type.
- [x] `styles.css` returns `200` with `text/css`.
- [x] Every JavaScript module and stylesheet request returns `200`.
- [x] No request incorrectly targets domain-root paths such as `/client.js`.
- [x] No required application asset request returns `404`, `403`, or a Python traceback.
- [x] Chrome has no module, MIME-type, JavaScript parse, or 404 errors.
- [x] The lobby controls and connection status are visible.

Evidence to capture: Network rows for the document, CSS, JavaScript modules,
the loaded lobby screenshot, and any console errors.

**Errors:** index.html is not displaying the correct url. While in testing, the url simply displays the network port which isn't what we want in the final product. Another error that's diplaying in the Console tab, is `Failed to load resource: the server responded with a http://10.111.34.232:8765/favicon.ico status of 404 (Not Found)`. Lastly, I could not find where a request could "incorrectly target domain-root paths such as /clients.js", This could be a good thing, as it would pass our test, but more specification on where to find that error would be needed before I can pass it.

**Clarification:** On a local run, the address bar is expected to show the
LAN URL, such as `http://10.111.34.232:8765/`; the port is part of the URL and
is required. The repository-prefixed URL requirement applies only after the
`client/` contents are published to GitHub Pages. The local server cannot make
the browser display a GitHub Pages URL.

**Notes:** I'm waiting to test this last checklist item because it looks like we need to push this version of the program to Github to really test it. So this will be deferred.

For the favicon message, filter DevTools Network by `favicon` and confirm that
the only 404 is the optional `/favicon.ico` request. This is a real missing
optional asset in the current build, but it does not prevent the application
HTML, CSS, JavaScript modules, or WebSocket from loading. Keep the broad
no-404 checkbox open until the favicon is added, or record the favicon as an
explicitly accepted non-blocking limitation. The revised “required application
asset” item may pass only when every required HTML, CSS, and JavaScript asset is
successful and the favicon 404 is separately recorded.

To check domain-root paths, use DevTools Network, reload the page, and inspect
the **Request URL** column for every CSS and JavaScript row. A repository-safe
request begins with the Pages repository prefix (for example
`/dodgeball-project/client.js`); a failing request begins at the domain root
(`https://USERNAME.github.io/client.js`). On the local server, `http://LAN-IP:
port/client.js` is correct because the local server serves the client at its
root. If no request uses the incorrect form, mark this item passed and note
“no domain-root asset request observed.”

## WebSocket endpoint and handshake

- [x] A local client requests `ws://<LAN-IP>:<port>/ws`, or the hosted client
  requests the explicitly configured backend endpoint.
- [x] An HTTPS hosted page uses `wss://`, not `ws://`.
- [x] The endpoint is not silently derived from the GitHub Pages hostname.
- [x] The WebSocket handshake returns `101 Switching Protocols`.
- [x] The first client message is a versioned `hello` with `request_id` and
  `client_name`.
- [x] The server returns `welcome` with player and connection identity.
- [x] Missing or unreachable endpoint configuration produces a useful visible error.
- [x] Local fallback still works through the documented `py -m server.main` flow.

Evidence to capture: exact WebSocket URL, handshake status, close code/reason,
server startup output, and relevant connection logs.

**Clarified procedure:**

1. In DevTools, open **Network**, enable **Preserve log**, reload, and filter
   by `WS`. Select the `/ws` row. The **Headers** pane shows the Request URL
   and `101 Switching Protocols` response; the **Messages** pane shows the
   JSON frames.
2. The first outbound message in **Messages** must be a `hello` object with
   `version`, `type`, `request_id`, and `client_name`. The next lobby action
   is `create_lobby` or `join_lobby`. Inbound frames must include `welcome`
   and then `lobby_state`.
3. In **Sources**, open `client/config.js` to verify `BACKEND_WS_URL`, or
   inspect the hosted page URL for the explicit `?ws=wss://.../ws` override.
   On HTTPS, the Request URL must begin with `wss://`; on local HTTP it may
   begin with `ws://LAN-IP:port/ws`.
4. To test the error path, load the local page with an intentionally invalid
   explicit endpoint, such as `?ws=not-a-websocket-url`, then click Create
   lobby. The page should show a configuration error rather than silently
   connecting to the Pages hostname. Restore the valid endpoint afterward.
**Manual Testing Notes:** Python terminal raised the correct error but the local LAN client still proceeded to create a lobby when it wasn't supposed to.

**Team clarification:** Re-run this error-path test in a fresh tab or after
closing the existing WebSocket. The client intentionally ignores a new Create
or Join click while a socket is already connecting or open, so an old valid
connection can make an invalid-endpoint test appear to succeed. In a fresh
session with `?ws=not-a-websocket-url`, clicking Create lobby must show the
configuration error and must not create a lobby. If it still creates one, keep
this item open as a client error-handling defect.


Record the relevant WS message, Request URL, and visible error in the evidence
section. These checks are observations in DevTools; they are not expected to
appear as a log panel on the game page.

## Lobby creation and guest join

- [x] Host clicks Create lobby after connecting.
- [x] Host receives `welcome` and `lobby_state`.
- [x] `lobby_state` contains a six-character join code and host roster entry.
- [x] Guest connects from the same LAN or hosted backend and sends `hello`.
- [x] Guest joins using the displayed code.
- [x] Both clients receive an updated `lobby_state` with both players.
- [x] Both clients show the same join code, roster, count, and setup phase.
- [x] Invalid join codes produce a visible structured rejection without closing the socket.

Expected initial sequence:

```text
GET /
GET /client.js
GET /styles.css
WebSocket CONNECT /ws -> 101 Switching Protocols
hello
create_lobby or join_lobby
welcome
lobby_state
```

## Lobby and setup regression

- [x] Create/join remains on lobby/setup; it does not open gameplay.
- [x] No canvas, gameplay timer, movement hint, or attack error appears before start.
- [x] Setup shows connected count, capacity, roster, player IDs/colors, and readiness.
- [x] Host sees round-count and turn-time controls.
- [x] Host sees Start Match and its readiness prerequisite.
- [x] Guest cannot configure rounds or turn duration.
- [x] Guest cannot start the match.
- [x] Direct unauthorized setup requests are rejected without state mutation.
- [x] Host configuration propagates to the guest before match start.
- [x] Guest and host ready/unready changes propagate immediately.
- [x] Start is blocked while any required player is unready.
- [x] No setup change starts gameplay by itself.

**Notes:** First unchecked item is too ambiguous with its testing method, and the second one has an error where the user cannot change to an Unready state. The page at the very least does not respond to reflect the unready state.

**Clarification:** For the first item, use a guest connection and send a
`host_config` or `start_match` request from that guest's WebSocket. The expected
response is `command_rejected` with code `NOT_HOST`; the roster, configuration,
phase, and readiness must remain unchanged. This is a protocol-level check and
can be observed in the guest WS **Messages** pane.

**Manual Testing Notes:** Opening the "Open from LAN clients:" link allows me to create a lobby, when it appears to be something that is not directly allowed.

The Ready/Unready result is not merely ambiguous. After a player is in `setup`,
clicking **Ready** must produce a `lobby_state` where that player's `ready` is
`true` and the button changes to **Unready**. Clicking it again must send
`ready: false`, produce a new `lobby_state` with `ready: false`, and restore the
button to **Ready**. If the second click does not do this, leave the item
unchecked and record it as a UI/state synchronization defect; it must be fixed
before final approval.

**Team clarification about the LAN link:** The LAN URL is intentionally allowed
to create a lobby. It serves the browser client and connects it to the Python
backend; the first connected browser that clicks **Create lobby** becomes the
player-host. The LAN link does not host the backend by itself. GitHub Pages is
frontend-only and requires a separately configured `wss://` backend before a
hosted page can create a lobby. This is expected behavior, not an authorization
defect.

## Pre-match command safety

- [x] Movement with A/D and arrow keys is attempted before Start Match.
- [x] Attack with E is attempted before Start Match.
- [x] The browser sends no gameplay command before `ACTIVE_TURN`.
- [x] An injected pre-match command is rejected by the server.
- [x] Rejected commands do not move players, change damage, consume an attack,
  or change phase.

**Notes:** I need more clarification on how to test the final two checklist items.

**Clarification:** Use the guest's WebSocket **Messages** pane while the lobby
is still in `lobby` or `setup`. A gameplay command frame has the form
`{"version":1,"type":"move_start","seq":1,"direction":"right"}` or
`{"version":1,"type":"attack","seq":2}`. Send one only through an
approved WebSocket test client or the project's protocol test harness; Chrome
DevTools can observe frames but does not provide a reliable raw-frame send
control for this application.

**Manual Testing Notes:** No WebSocket header appears in Network in the devtools.

**Team clarification:** The WebSocket row is created only after clicking
**Create lobby** or **Join**. Open DevTools first, enable **Preserve log**,
reload, set the Network filter to `WS` or `websocket`, and then perform the
action. Select the `/ws` row; its **Headers** pane contains the handshake and
its **Messages** pane contains the JSON frames. If no row appears in a fresh
session, capture the Console error and leave the protocol-injection checks open.

The expected result is an inbound `command_rejected` with a code such as
`BAD_PHASE`, and no change in the next `lobby_state` or `state_snapshot`.
Compare phase, player position, damage, attack-used state, and revision before
and after the attempt. If any of those change, record a defect. If a raw-frame
test client is unavailable, leave both items unchecked and record “not tested”
rather than treating the browser's keyboard gating as proof of server rejection.

## Valid match start and gameplay

- [x] All required players are marked ready.
- [x] Host starts the match.
- [x] Both clients enter the game screen only after an authoritative active snapshot/event.
- [x] The first active snapshot contains `ball-1` or another non-empty ball list.
- [x] Stage, player colors, ball, round, timer, and active-player indicator render, and the active snapshot contains the required timer field. **(I have notes on this one)**
- [x] The active player can move and attack.
- [x] Inactive-player commands are rejected without state mutation.
- [x] Ball motion and boundary behavior are visible or confirmed in snapshots.
- [x] A late join after match start is rejected without changing the roster.
- [x] Round and match result behavior is consistent with the current implementation.

Scoring note: the score recipient and starting-score model remain explicitly
deferred because project documents contain conflicting requirements. Record
observed behavior and defects, but do not treat it as an approved final rule.

Evidence to capture: first active `state_snapshot`, before/after score and
damage values for a contact, and any `command_rejected` message.

**Notes:** Stage and timer do not appear in the snapshots in WS Messages.

**Team clarification:** The snapshot is not expected to contain a field named
`stage` or `timer`. The authoritative snapshot fields are `round_number`,
`active_player_id`, `remaining_turn_ticks`, `players`, and `balls`. The client
uses its fixed 1280×720 canvas configuration to render the stage, and converts
`remaining_turn_ticks` using the configured tick rate for the visible timer.
Verify the JSON fields and the rendered game screen separately. If the canvas
or visible timer is missing, or `remaining_turn_ticks` is absent, leave this
item unchecked and record the exact evidence.

**Clarified procedure:** In the WS **Messages** pane, locate the first
`state_snapshot` whose `phase` is `active_turn`. Confirm it contains
`active_player_id` and a non-empty `balls` array, including `ball-1` for a
normal fresh match. The same frame should contain players, round number, and
remaining turn ticks. Both clients should display the game screen only after
receiving this frame; a screen change before it is a failure.

For inactive-player safety, wait until the snapshot identifies the other client
as `active_player_id`. Attempt movement or attack from the inactive client and
inspect its outbound WS frames and the following snapshots. The server must
return `command_rejected` (or the browser must send no frame because its
authoritative phase gate blocks it), and the inactive player's position,
damage, attack-used state, and snapshot revision must not change because of the
attempt. A protocol injection should be used when verifying server-side
rejection; an ordinary key press verifies only the browser-side gate.

## Host-disconnect regression

- [x] Host disconnects while a guest is connected.
- [x] Guest receives the terminal `host_disconnected` indication.
- [x] Guest socket closes or enters the documented terminal state.
- [x] Lobby and tick activity stop; the lobby cannot be reused.
- [x] Further movement, attack, setup, or start commands do not mutate state.
- [x] Server logs show cleanup for host, guest, lobby, and transport sessions.

Evidence to capture: guest screenshot, WebSocket close code/reason, server logs,
and a final trace showing no post-disconnect mutation.

**Notes:** The final two checklist items are ambiguous in their testing method.

**Clarification:** After the host browser closes its tab or the host server
connection is stopped, keep the guest DevTools open. The guest should first
receive a `host_disconnected` WS message and then receive a close event; the
guest UI should show the terminal host-disconnected state. Attempting to reuse
the old lobby code from a new client should fail, and any post-disconnect
movement/setup/start frame should be rejected or have no effect. Compare the
last pre-disconnect snapshot with the final trace to confirm no tick, position,
damage, score, or revision mutation occurs afterward.

The current server prints startup information but does not emit a dedicated
per-session cleanup summary. Therefore the server-log checkbox cannot be
passed by looking for a specific cleanup line in this version. Record the
terminal's available shutdown output and use the guest WS close event, removed
lobby behavior, and no-post-disconnect mutation as the authoritative evidence.
If a dedicated cleanup log is required for release, record it as a separate
observability defect rather than marking this test passed.

**Team disposition:** The guest close event and no-post-disconnect mutation can
verify runtime behavior, but they do not prove that cleanup was logged. Keep
the server-log item open unless the missing cleanup logging is explicitly
accepted as a release limitation.

## Final approval gate

- [x] No blocker or high-severity LAN/lobby/setup defect remains.
- [x] Local LAN flow is approved.
- [x] Hosted GitHub Pages flow is approved, if applicable.
- [x] HTTPS/WSS termination and LAN routing were tested, if applicable.
- [x] Approved with documented limitations, if any.
- [x] Not approved; defects are recorded below.

Defect IDs, severity, and notes:

Team review disposition: the LAN client link is allowed to create lobbies; the
Python server owns the lobby and simulation. GitHub Pages serves only the
frontend and requires the separately configured WSS backend. Final approval is
still blocked by the zero-test evidence, unresolved Ready/Unready behavior,
the fresh-session invalid-endpoint retest, active snapshot/timer evidence,
protocol-injection evidence, hosted deployment evidence, and any explicitly
unaccepted observability limitations.

______________________________________________________________________________

______________________________________________________________________________

______________________________________________________________________________

User approval/name: ___Stockton______  Date: ___12/2/2026_____
