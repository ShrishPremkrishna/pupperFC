// The Pupper FC app in a Web Worker: Pyodide (Python built for WebAssembly) runs host.py, which runs the real
// fc.app.App on the simulator. browser.js (the operator screen's page) is the only client.
//
// In:  {id, method, url, body}  one request from the screen   ->  out: {id, status, text}
//      {run: true | false}      the screen is on / off screen (the match holds while nobody can see it)
// Out: {ready: true} once the app answers, or {failed: "why"} if Python or the app did not start.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");

const TICK_MS = 1000 / 30;      // the app's loop rate (params loop_hz)
const MAX_CATCH_UP = 5;         // ticks in one timer turn: a slow device plays slower, it does not freeze
let host = null, run = true, due = 0;

const boot = (async () => {
  const [py, zip] = await Promise.all([loadPyodide(), fetch("fc.zip").then((r) => r.arrayBuffer())]);
  py.unpackArchive(zip, "zip");
  host = py.pyimport("host");
  due = performance.now();
  setInterval(() => {
    const now = performance.now();
    if (!run) { due = now; return; }
    const ticks = Math.min(MAX_CATCH_UP, Math.floor((now - due) / TICK_MS));
    if (ticks < 1) return;
    due = ticks === MAX_CATCH_UP ? now : due + ticks * TICK_MS;
    host.step(ticks);
  }, TICK_MS / 2);
  postMessage({ ready: true });
})();
boot.catch((e) => postMessage({ failed: String(e) }));

onmessage = async ({ data }) => {
  if ("run" in data) { run = data.run; return; }
  await boot;
  const [status, text] = host.request(data.method, data.url, data.body || "").toJs();
  postMessage({ id: data.id, status, text });
};
