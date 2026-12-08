# Pupper FC website

The project page at [shrish.io/pupperfc](https://shrish.io/pupperfc/). Written Dec 7, 2026, after the demo. It changes
nothing in `fc/` (the one sim change made alongside it is in [STATUS](../fc/STATUS.md#after-the-demo)).

The page embeds the real operator screen (`fc/ui/play.html`), and the screen talks to the real app (`fc.app.App` on the
simulator). There is no server: the app runs in the visitor's browser, in Pyodide (Python built for WebAssembly).

| File | What it is |
| --- | --- |
| `index.html`, `site.css`, `site.js` | The page. Its look is the screen's own kit (`fc/ui/kit`); `site.css` adds layout |
| `font.css` | A display face for systems without DIN Condensed |
| `media/` | The match video (`match.mp4`, 960 px wide, no sound) and a frame from it, the two player cards from the Demo Day slides, and the photos. All resized, no metadata |
| `play/browser.js` | Loaded first by the screen: sends its `/state`, `/api/...` and `/action` requests to the worker |
| `play/engine.js` | The Web Worker: loads Pyodide, unpacks `fc.zip`, ticks the app 30 times a second |
| `play/host.py` | Runs `fc.app.App` with no threads, sockets or disk, and answers the screen's requests. Holds the site's sim settings |
| `play/web.css` | What the screen changes on the web: no Switch to Live, and a one-column layout on phones |
| `build.py` | Copies all of it, the screen and the `fc` modules the app loads in sim into one folder of static files |

## Build and publish

```sh
python3 site/build.py ~/workspace/shrish-io/pupperfc     # from final_project/; replaces that folder
```

The site is GitHub Pages from the `shrish-io` repository: commit the `pupperfc/` folder there and push `main`.
To look at a build first, serve the folder above it (`python3 -m http.server --directory ~/workspace/shrish-io`) and
open `/pupperfc/`. Opening the files straight from disk does not work: the worker needs http.

Wide windows show the screen as the laptop does, scaled to fit. Under 700 px the screen lays itself out as one column
(`play/web.css`); in the page it then shows the match, its buttons and the stops, and the full screen (`play/`) has the
rest.

The page loads Pyodide 0.27.7 from the jsDelivr CDN (about 10 MB, cached by the browser after the first visit).
