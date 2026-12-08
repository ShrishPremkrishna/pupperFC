// Pupper FC website. Two jobs; everything else on the page is plain HTML and CSS.
"use strict";

// The operator screen is built for a laptop window and needs about 1000 px of width. In a stage of 700 px or more it
// is laid out at 1000 px or more and scaled down to fit. In a narrower stage (a phone) it lays itself out as one
// column (play/web.css) and tells us its height (play/browser.js); the stage takes that height.
const stage = document.querySelector(".stage"), screen = stage.querySelector("iframe");
let columnHeight = 0;
const fit = () => {
  const phone = stage.clientWidth < 700 && columnHeight > 0, k = phone ? 1 : Math.min(1, stage.clientWidth / 1000);
  stage.toggleAttribute("data-phone", phone);
  screen.style.width = `${100 / k}%`;
  screen.style.height = phone ? `${columnHeight}px` : `${100 / k}%`;
  screen.style.transform = `scale(${k})`;
};
addEventListener("message", (e) => {
  if (e.source !== screen.contentWindow || !e.data.screenHeight) return;
  columnHeight = e.data.screenHeight;
  fit();
});
// The screen loads while this page does. If it reported its height before the listener above existed, read it here.
columnHeight = screen.contentDocument?.getElementById("app")?.offsetHeight || 0;
new ResizeObserver(fit).observe(stage);

// A Copy button on every command block.
for (const pre of document.querySelectorAll("pre")) {
  const b = document.createElement("button");
  b.type = "button"; b.className = "btn"; b.textContent = "Copy";
  b.onclick = async () => {
    await navigator.clipboard.writeText(pre.querySelector("code").textContent);
    b.textContent = "Copied";
    setTimeout(() => { b.textContent = "Copy"; }, 1500);
  };
  pre.append(b);
}
