// Drives my brief builder (index.html) in headless Chrome: loads the photos, fills the ranges, costs and sources from a JSON file,
// checks the 3D sketch follows the depth range, reads the three wheel drawings, writes the brief and prints it to a one-page PDF.
// Usage: node tools/run_brief.mjs docs/brief-values.json evidence-brief
import { chromium } from "playwright-core";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const [valuesFile, tag] = process.argv.slice(2);
const V = JSON.parse(fs.readFileSync(valuesFile, "utf8"));
const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome",
  args: ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });
const errors = [];
page.on("pageerror", e => errors.push(e.message));
await page.goto(`file://${root}/index.html`);
await page.waitForFunction(() => document.querySelector("#model-view canvas"), null, { timeout: 60000 });
const status = () => page.textContent("#model-status");
const run = { tag, errors, model_status_before: await status() };

await page.setInputFiles("#photos", V.photos.map(f => path.join(root, f)));
await page.waitForFunction(n => document.querySelectorAll("#photo-preview img").length === n, V.photos.length);
run.photos_in_contact_sheet = await page.$$eval("#photo-preview img", x => x.length);

for (const [id, value] of Object.entries(V.fields)) {
  if (await page.$eval(`#${id}`, e => e.tagName) === "SELECT") await page.selectOption(`#${id}`, value);
  else await page.fill(`#${id}`, String(value));
}
run.model_status_after = await status();
await page.fill("#depth-max", String(V.fields["depth-max"] + 60));
run.model_status_when_depth_raised = await status();
await page.fill("#depth-max", String(V.fields["depth-max"]));
await page.waitForTimeout(1200);
await page.locator("#model-view").scrollIntoViewIfNeeded();
await page.screenshot({ path: `${root}/docs/${tag}-builder.png` });

run.wheels = await page.$$eval(".vehicle", cards => cards.map(c => ({
  vehicle: c.dataset.vehicle, drop_mm: Number(c.dataset.dropMm), share_of_radius: Number(c.dataset.dropShare) })));
await page.locator("#vehicles").screenshot({ path: `${root}/docs/${tag}-scenarios.png` });

await page.click("#update-brief");
run.report = await page.$$eval("[id^=report-]", els => Object.fromEntries(
  els.filter(e => !["report-thumbs", "report-notes", "report-sources", "report-wheels"].includes(e.id)).map(e => [e.id, e.textContent.trim()])));
run.brief_thumbnails = await page.$$eval("#report-thumbs img", x => x.length);
await page.emulateMedia({ media: "print" });
await page.pdf({ path: `${root}/docs/${tag}.pdf`, landscape: true, format: "A4", printBackground: true, preferCSSPageSize: true });
await page.screenshot({ path: `${root}/docs/${tag}-print-view.png`, fullPage: true });
fs.writeFileSync(`${root}/docs/${tag}-run.json`, JSON.stringify(run, null, 1) + "\n");
console.log(JSON.stringify(run, null, 1));
await browser.close();
process.exit(errors.length ? 1 : 0);
