import { chromium } from "playwright-core";
import AxeBuilder from "@axe-core/playwright";
import assert from "node:assert/strict";
import { readFileSync, mkdirSync } from "node:fs";
import { spawn } from "node:child_process";
import { setTimeout as delay } from "node:timers/promises";
const data = JSON.parse(readFileSync("website/catalog.json"));
mkdirSync(".local", { recursive: true });
const server = spawn(
  "python3",
  [
    "-u",
    "-m",
    "http.server",
    "0",
    "--bind",
    "127.0.0.1",
    "--directory",
    "website",
  ],
  { stdio: ["ignore", "pipe", "ignore"] },
);
let browser;
try {
  const base = await new Promise((resolve, reject) => {
    server.stdout.once("data", (d) =>
      resolve("http://127.0.0.1:" + String(d).match(/port (\d+)/)[1] + "/"),
    );
    server.once("exit", () => reject(Error("Static server failed")));
  });
  browser = await chromium.launch({ channel: "chrome", headless: true });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 980 },
    permissions: ["clipboard-read", "clipboard-write"],
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (err) => {
    console.error(err.message);
    errors.push(err.message);
  });
  page.on("console", (msg) => {
    if (msg.type() === "error") {
      errors.push(msg.text());
      console.error(msg.text());
    }
  });
  page.setDefaultTimeout(8000);
  await page.goto(base);
  const q = (s) => page.locator(s),
    click = (s) => q(s).click();
  const snap = async (name) => {
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(
      () => !document.querySelector("#notice").textContent,
    );
    await delay(180);
    await page.screenshot({ path: ".local/" + name + ".png" });
  };
  async function audit(label) {
    const { violations } = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();
    for (const v of violations)
      errors.push([label, v.id, v.nodes[0].target, v.nodes[0].failureSummary]);
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      label + " overflow",
    );
  }
  await q("tbody").waitFor();
  await snap("library");
  await audit("library");
  for (const width of [320, 768, 820, 1024, 1280, 1440]) {
    await page.setViewportSize({ width, height: 980 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      "overflow " + width,
    );
  }
  await click("#mode");
  await snap("light");
  await audit("light");
  await click("#mode");
  await page.keyboard.press("/");
  assert(await q("#query").evaluate((el) => el === document.activeElement));
  await q("#query").fill("missing data");
  assert(await q('[href="#DE-006"]').count());
  await q("#query").fill("");
  for (const [key, text] of Object.entries({
    tech: "Apache Spark",
    level: "Advanced",
    sev: "P2 High",
    cat: "Distributed computing",
  }))
    await q('[data-key="' + key + '"]').selectOption({ label: text });
  assert.equal(
    await q(".caseid")
      .allTextContents()
      .then((x) => x.join()),
    "DE-007",
  );
  await click('[data-save="DE-007"]');
  await click('a[href="#saved"]');
  await page.reload();
  await q('[data-save="DE-007"]').waitFor();
  await click('[data-save="DE-007"]');
  await q("#empty").waitFor();
  await click("#shuffle");
  await q("textarea").waitFor();
  await click("#share");
  assert.equal(
    await page.evaluate(() => navigator.clipboard.readText()),
    page.url(),
  );
  await click('nav [href="#on-call"]');
  await q("#notes").waitFor();
  await snap("oncall");
  await click('[data-act="replace"]');
  assert.match(await q("#feedback").innerText(), /First confirm/);
  for (let i = 0; i < 8; i++) await click('[data-step="' + i + '"]');
  assert.match(await q("#notes").innerText(), /End of file/);
  await click("#hint");
  await click("#hint");
  for (const name of ["retry", "zero", "replace"])
    await click('[data-act="' + name + '"]');
  await q("#restart").waitFor();
  await audit("recovery");
  await click("#restart");
  for (const m of Object.values(data.cases)) {
    await page.goto(base + "#" + m.id);
    await q("textarea").waitFor();
    await click("#run");
    const wait = async (id) => {
      await page.waitForFunction(
        (id) => !document.querySelector(id).disabled,
        id,
        { timeout: 24000 },
      );
    };
    await wait("#run");
    const rows = await q("#answer tbody tr").evaluateAll((tr) =>
      tr.map((r) => Array.from(r.cells, (x) => x.textContent)),
    );
    console.log(
      m.id,
      rows.length,
      rows.length ? "" : await q("#answer").innerText(),
    );
    assert.deepEqual(
      rows,
      m.before.rows.map((row) => row.map(String)),
    );
    await click("#solution summary");
    await click("#verify");
    await wait("#verify");
    assert.match(await q("#proof").innerText(), /passed/);
    if (m.id === "DE-006") {
      await audit("detail");
      // Check the first frame of each switch, before the slower axe scan.
      for (const light of [true, false]) {
        const matched = await page.evaluate((expectedLight) => {
          document.querySelector("#mode").click();
          return (
            document.documentElement.classList.contains("light") ===
              expectedLight &&
            getComputedStyle(document.querySelector(".brand")).color ===
              getComputedStyle(document.body).color
          );
        }, light);
        assert(matched, "Brand contrast must follow the theme immediately");
        if (light) await audit("detail-light");
      }
      for (const sql of [
        "SHOW TABLES",
        "DESCRIBE live",
        "SELECT count(*) FROM live",
      ]) {
        await q("textarea").fill(sql);
        await click("#run");
        await wait("#run");
        assert(await q("#answer tr").count(), await q("#answer").innerText());
      }
      await q("textarea").fill(m.sql.diagnose);
      await click("#copySql");
      assert.equal(
        await page.evaluate(() => navigator.clipboard.readText()),
        m.sql.diagnose,
      );
      await q("textarea").fill("DELETE FROM live");
      await click("#run");
      assert.match(await q("#answer").innerText(), /read-only/);
    }
  }
  await page.setViewportSize({ width: 375, height: 820 });
  await audit("mobile-detail");
  await click('nav [href="#library"]');
  await q("#list").waitFor();
  await snap("mobile");
  await audit("mobile");
  await click(".feature");
  await click('[data-step="1"]');
  await audit("mobile-shift");
  await page.reload();
  await q("#notes").waitFor();
  assert.equal(
    await page.evaluate(
      () => JSON.parse(localStorage.getItem("il.done")).length,
    ),
    Object.keys(data.cases).length,
  );
  assert.deepEqual(errors, []);
  console.log("Browser journeys, SQL replays and axe checks passed");
} finally {
  await browser?.close();
  server.kill();
}
