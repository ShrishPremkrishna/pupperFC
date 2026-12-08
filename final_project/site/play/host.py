"""Pupper FC inside a browser tab: the real app (fc.app.App, sim source) with no server around it.

engine.js runs this file in Pyodide (Python built for WebAssembly) inside a Web Worker. Its timer calls step(); the
operator screen's requests arrive through request(), which answers them the way fc.app.make_handler does.

A worker has no threads, no sockets and no disk worth keeping, so three things are swapped before the app is built:
- the clock: time.monotonic() is a counter that step() moves one loop period per tick. The match runs on ticks, so
  a tab the browser slows down plays slower instead of skipping;
- Thread.start runs its target in place (in sim the app's only side job is closing a run);
- RunLog, which makes a run folder and a writer thread, becomes one that keeps nothing.
"""
import json
import random
import threading
import time
from pathlib import Path

_now = 1000.0
time.monotonic = lambda: _now
threading.Thread.start = lambda self: self.run()

import fc.app as fcapp          # noqa: E402 - after the swaps above
from fc import ops as OPS       # noqa: E402


class NoRunLog:
    """fc.runlog.RunLog's interface, nothing stored."""

    def __init__(self, test, params, meta=None, root=None):
        self.test, self.t0, self.dir = test, time.monotonic(), Path(f"browser-{test}")

    def event(self, rec):
        pass

    def finish(self, summary):
        return {"test": self.test, "duration_s": round(time.monotonic() - self.t0, 2), **summary}


fcapp.RunLog = NoRunLog

# Sim settings for the website only (the brain and the play preset are the demo's). They go into the base params, so
# they stay under any preset the screen loads. Measured over 20 sim matches each: the defaults gave under one goal a
# match, nearly all blue's; these give about 1.6 in two minutes, shared between the teams.
SITE_PARAMS = {
    "match_s": 120.0,            # the length of the Demo Day matches
    "sim_trap_s": 3.0,           # the sim's referee frees a ball stuck on a fence after 3 s (default 6)
    "sim_yaw_bias_a_deg": 0.0,   # no heading-dependent error in the tag heading (default: up to 11 degrees, which
    "sim_yaw_bias_b_deg": 0.0,   # sent most shots wide)
}

app = fcapp.App(source="sim", seed=random.randrange(2 ** 31))    # a different match on every visit
app.base_params.update(SITE_PARAMS)
app.preset({"op": "load", "name": fcapp.DEFAULT_PRESET})    # as fc.app.main does at start
DT = 1.0 / float(app.params["loop_hz"])
NO_LIVE = "Live needs the two robots and the overhead camera. Run it yourself to switch."


def step(ticks: int) -> None:
    """Advance the app by `ticks` loop periods."""
    global _now
    for _ in range(ticks):
        _now += DT
        app.tick(DT)


def request(method: str, url: str, body: str) -> tuple[int, str]:
    """One request from the operator screen -> (HTTP status, JSON text). Only the routes play.html uses."""
    path, _, query = url.partition("?")
    if method == "GET" and path == "/state":
        return 200, json.dumps(app.state(lite="lite=1" in query))
    if method == "GET" and path == "/api/ops":
        return 200, json.dumps(OPS.manifest(app))
    if method != "POST" or path not in ("/api/op", "/action"):
        return 404, json.dumps({"ok": False, "error": "not found"})
    args = json.loads(body or "{}")
    if path == "/action":
        res = app.action(args)
        return (200 if res.get("ok") else 400), json.dumps(res)
    if args.get("op") == "app.source":      # the real app restarts itself on the camera: nothing to restart into here
        return 409, json.dumps({"ok": False, "error": NO_LIVE})
    res = OPS.call(app, args.get("op"), args.get("args", {}))
    code = 200 if res.get("ok") else {"unknown_op": 404, "bad_args": 400}.get(res.get("code"), 409)
    return code, json.dumps(res)


step(10)    # the app has seen the field before the first request (the page starts a match at once)
