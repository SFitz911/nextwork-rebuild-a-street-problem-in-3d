// Renders the synthetic "photos" (JPEG, 1280x960) from tools/scene.html in headless Chrome with WebGL.
import { chromium } from "playwright-core";
import path from "node:path";
const here = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const views = process.argv.slice(2).length ? process.argv.slice(2) : ["context-front", "context-back", "left", "right", "close-up", "scale-reference"];
const b = await chromium.launch({ executablePath: "/usr/bin/google-chrome", args: ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
for (const v of views) {
  const p = await b.newPage({ viewport: { width: 1280, height: 960 } });
  await p.goto(`file://${here}/tools/scene.html#${v}`); await p.waitForFunction(() => document.title.startsWith("rendered"), null, { timeout: 120000 });
  await p.screenshot({ path: `${here}/photos/${v}.jpg`, type: "jpeg", quality: 88 }); await p.close(); console.log("wrote photos/" + v + ".jpg");
}
await b.close();
