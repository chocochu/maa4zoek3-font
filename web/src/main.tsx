import { render } from "preact";
import { App } from "./App.tsx";

const site = document.getElementById("site")!;
render(<App />, site);

// A fallback font would draw the board frame and the commands on top of each other.
const faces = await document.fonts.load("16px maa4zoek3", "一萬").catch(() => []);
site.dataset.font = faces.length ? "ready" : "missing";
