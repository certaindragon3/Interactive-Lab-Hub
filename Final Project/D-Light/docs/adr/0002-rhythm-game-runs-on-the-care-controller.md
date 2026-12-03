# The rhythm game runs on the care controller (jarvis), not on the flower

The joystick and a 135×240 colour Mini PiTFT are on jarvis, the team's handheld care controller, not on the sunflower's Pi; the game's speaker is plugged into jarvis too. So the Rhythm Round runs on jarvis, where input, picture and sound share one clock, and learns about the Sun Goal the same way the care controller already learns about the flower: by polling the web flower's `GET /api/state` (`today`, `today_sun`) over the network. A good Grade asks the flower to celebrate through the web flower's existing `POST /api/demo/flower {"cmd": "joy"}`. Nothing on the flower's Pi changes.

## Considered options

- **Inside the flower's process** (ADR-0001): needed only if the joystick were on the flower's mux-shared bus. It is not.
- **Music from the flower's speaker**, started over HTTP: rejected. Campus Wi-Fi adds tens to hundreds of milliseconds of jitter between the music and jarvis's picture and stick, which breaks judging.
- **A fourth menu item in the care controller**: needs edits to the teammate's `flow.py` and `screen.py`. Deferred until the team integrates.

## Consequences

- The game package stays independent of the care controller. For now `jarvis_rhythm.py` runs it on its own, and the care controller must be stopped while it runs, because both want the screen and the stick. The integration path is a short hook in `jarvis_care.py` (written up in `rhythm/JARVIS_CARE_HOOK.md`, not applied) once its author agrees.
- Unlock depends on the network: if the web flower is unreachable, there is no Unlock (a Forced Round still works).
- The course boot screen (`piscreen.service`) also drives the TFT and must be stopped before either program uses it.
