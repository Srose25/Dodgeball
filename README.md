# Dodgeball LAN

An authoritative multiplayer dodgeball prototype for local-area network play.
The Python server owns the lobby, protocol validation, turns, physics, balls,
scoring, and results. Browser clients send player intents and render the
authoritative snapshots they receive.

## Instructions for Build and Use

### Install and run the local server

From the project root, install the Python dependency:

```powershell
py -m pip install -r requirements.txt
```

Start the LAN server:

```powershell
py -m server.main
```

Open the printed `localhost` URL on the host computer. Other players on the
same network should use the printed LAN URL, such as
`http://192.168.1.25:8765/`. Do not use `http://0.0.0.0:<port>/`; that is only
the server bind address.

The first connected browser that selects **Create lobby** becomes the player-
host. Other players join with the six-character lobby code. The host configures
the match and starts it after the players are ready.

### Run the deterministic simulation smoke check

```powershell
py -m simulation
```

This prints several authoritative snapshot values while exercising setup,
match start, movement, attack, turns, results, and reset-to-setup behavior.

### Run tests and compilation checks

```powershell
py -m unittest discover -s tests -p "test_*.py" -v
py -m compileall -q client server shared simulation tests
```

### Hosted frontend

GitHub Pages can serve the contents of `client/`, but it does not host the
Python backend or lobby. Set `BACKEND_WS_URL` in `client/config.js` to a
browser-reachable endpoint such as `wss://example.test/ws`. An HTTPS GitHub
Pages site must use `wss://`; TLS termination is provided by a reverse proxy,
tunnel, or other external gateway in front of the Python server. See
[documents/Sprint 2 Deployment.md](documents/Sprint%202%20Deployment.md) for
the deployment boundary and [documents/User Testing/Manual Testing and Gate
Checklists.md](documents/User%20Testing/Manual%20Testing%20and%20Gate%20Checklists.md)
for the manual approval checks.

## Development Environment

To recreate the development environment, you need:

* Python 3.12 or newer
* `websockets>=13,<16`
* A modern browser with ES module and WebSocket support, such as Chrome or Edge

The dependency is specified in [requirements.txt](requirements.txt).

## Useful Websites to Learn More

The following references describe the technologies used by the project:

I found these websites useful in developing this software:

* [Python Documentation](https://docs.python.org/3/)
* [websockets Documentation](https://websockets.readthedocs.io/)
* [MDN WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
* [MDN JavaScript Modules](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules)

## Future Work

The following items remain before the sprint and final manual approval are
complete:

* [ ] Smooth the Ready/Unready UI and verify authoritative state synchronization.
* [ ] Add or formally accept the missing connection, firewall, and cleanup logs.
* [ ] Add a favicon and remove the remaining optional asset 404.
* [ ] Re-test invalid WebSocket endpoint handling in a fresh browser session.
* [ ] Complete hosted GitHub Pages, HTTPS/WSS, and LAN approval evidence.
* [ ] Decide the final score recipient and starting-score model, then update the
  simulation, protocol wording, architecture records, and regression tests.
* [ ] Consider authoritative stage metadata if the fixed 1280×720 client stage
  becomes configurable.
