// Loaded first by the web copy of the operator screen (build.py adds the tag to fc/ui/play.html). The screen itself
// is unchanged: it still asks for /state, /api/ops, /api/op and /action. Here those requests go to engine.js (the app,
// running in a Web Worker) instead of a server on the laptop.
"use strict";
(() => {
  const engine = new Worker("engine.js"), waiting = new Map();
  let nextId = 1, ready = false;

  const realFetch = window.fetch.bind(window);
  window.fetch = (url, init = {}) => {
    const path = String(url);
    if (!/^\/(state|api\/|action)/.test(path)) return realFetch(url, init);
    // No timeout while Python loads: the screen's poller would call a slow first answer "app not reachable".
    return new Promise((resolve) => {
      waiting.set(nextId, resolve);
      engine.postMessage({ id: nextId++, method: init.method || "GET", url: path, body: init.body });
    });
  };
  engine.onmessage = ({ data }) => {
    if (data.ready) { ready = true; overlay(null); return; }
    if (data.failed) { console.error(data.failed); overlay("SIMULATION DID NOT LOAD: RELOAD THE PAGE"); return; }
    waiting.get(data.id)(new Response(data.text, { status: data.status, headers: { "Content-Type": "application/json" } }));
    waiting.delete(data.id);
  };

  // The screen's own "app is starting" overlay (#switching) covers the wait for Python.
  const overlay = (text) => {
    document.getElementById("switching").toggleAttribute("data-on", text !== null);
    if (text) document.getElementById("switchingT").textContent = text;
  };

  // The page embeds this screen as play/?embed.
  const embedded = location.search.includes("embed");
  if (embedded) document.documentElement.dataset.embed = "";

  document.addEventListener("DOMContentLoaded", () => {
    if (!ready) overlay("STARTING SIMULATION");
    document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: "web.css" }));
    // Switch to Live and Test bench need the laptop app: one link to the instructions takes their place.
    const run = Object.assign(document.createElement("a"), { className: "btn mini", href: "../#run", target: "_top", textContent: "Run it yourself" });
    document.querySelector(".brand").append(run);
    if (embedded) {
      // A match is already under way when a visitor arrives.
      fetch("/api/op", { method: "POST", body: JSON.stringify({ op: "match.play_here", args: {} }) });
      // On a phone the screen is one tall column (web.css): the page sizes its frame from this height (site.js).
      const app = document.getElementById("app");
      new ResizeObserver(() => parent.postMessage({ screenHeight: app.offsetHeight }, location.origin)).observe(app);
    }
    // Hold the match while the screen is scrolled away or the tab is hidden.
    let onScreen = true;
    const tell = () => engine.postMessage({ run: onScreen && !document.hidden });
    new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; tell(); }).observe(document.documentElement);
    document.addEventListener("visibilitychange", tell);
  });
})();
