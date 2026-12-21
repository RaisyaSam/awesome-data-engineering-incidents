import icons from "./vendor/icons.js";
import highlight from "./vendor/syntax.js";
import { query } from "./sql.js";
const $ = (s) => document.querySelector(s),
  page = $("#page");
const esc = (v) =>
  String(v)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const icon = (k) => icons[k] || "";
const get = (k, d) => {
  try {
    return JSON.parse(localStorage.getItem("il." + k)) ?? d;
  } catch {
    return d;
  }
};
const set = (k, v) => {
  try {
    localStorage.setItem("il." + k, JSON.stringify(v));
  } catch {
    notify("Storage unavailable. Progress will only last for this visit.");
  }
};
let timer;
function notify(msg) {
  $("#notice").textContent = msg;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#notice").textContent = ""), 2400);
}
const { cases, index, init, diff, guard, files, source, header, historyRows } =
  await fetch("catalog.json").then((r) => r.json());
const all = Object.values(cases),
  done = new Set(get("done", [])),
  saved = new Set(get("saved", []));
let current,
  filters = {},
  snips = [];
function theme(light) {
  document.documentElement.classList.toggle("light", light);
  $("#mode").innerHTML = icon(light ? "moon" : "sun");
  $("#mode").ariaLabel = "Switch to " + (light ? "dark" : "light") + " mode";
}
theme(get("light", false));
$("#mode").onclick = () => {
  let light = !document.documentElement.classList.contains("light");
  theme(light);
  set("light", light);
};
$("#shuffle").innerHTML = icon("dice-5") + "<span>Random challenge</span>";
$("#shuffle").ariaLabel = "Random challenge";
$("#shuffle").onclick = () => {
  const options = all.filter((x) => x.id !== current);
  location.hash = options[Math.floor(Math.random() * options.length)].id;
};
function bookmark(id) {
  const marked = saved.has(id);
  return `<button class="plain" data-save="${id}" aria-label="Bookmark ${id}" aria-pressed="${marked}">${icon(marked ? "bookmark-check" : "bookmark")}</button>`;
}
function complete(id) {
  done.add(id);
  set("done", [...done]);
  notify("Completed " + id);
}
function severity(m) {
  return `<span class="sev ${m.severity}"><i class="dot"></i>${m.severity} ${index.severity[m.severity]}</span>`;
}
function level(m) {
  const i = index.difficulty.indexOf(m.difficulty);
  return `<span class="level ${m.difficulty}"><span class="bars" aria-hidden="true">${[0, 1, 2].map((n) => '<i class="' + (i >= n ? "on" : "") + '"></i>').join("")}</span>${m.difficulty}</span>`;
}
const duration = (m) =>
  `<span class="time">${icon("clock-3")}${m.minutes} min</span>`;
const category = (m) => m.categories.map((v) => index.categories[v - 1]);
function dropdown(k, label, items) {
  return `<label class="select"><select data-key="${k}" aria-label="${label}"><option value="">${label}</option>${items.map((x) => `<option ${filters[k] === x ? "selected" : ""}>${esc(x)}</option>`).join("")}</select>${icon("chevron-down")}</label>`;
}
function rows() {
  let results = all.filter(
    (m) =>
      (current !== "saved" || saved.has(m.id)) &&
      (!filters.tech || m.technologies.includes(filters.tech)) &&
      (!filters.cat || category(m).includes(filters.cat)) &&
      (!filters.level || filters.level === m.difficulty) &&
      (!filters.sev || filters.sev.startsWith(m.severity)) &&
      (filters.q || "")
        .toLowerCase()
        .split(/\s+/)
        .every((w) =>
          [
            m.title,
            m.id,
            m.symptom,
            m.context,
            m.industry,
            ...m.technologies,
            ...category(m),
          ]
            .join(" ")
            .toLowerCase()
            .includes(w),
        ),
  );
  $("#matches").textContent = results.length;
  $("#list").innerHTML = results.length
    ? `<table class="cases" aria-label="Incidents"><thead><tr><th>ID</th><th>Incident</th><th>Severity</th><th>Difficulty</th><th>Time</th><th aria-label="Bookmarks"></th></tr></thead>
 <tbody>${results.map((m) => `<tr><td class="caseid">${m.id}</td><td><a class="title" href="#${m.id}">${esc(m.title)}</a>${done.has(m.id) ? '<span class="checked" role="img" aria-label="Complete">✓</span>' : ""}<span class="meta">${esc(m.industry)} &nbsp;·&nbsp; ${category(m)[0]}</span></td><td>${severity(m)}</td><td>${level(m)}</td><td>${duration(m)}</td><td>${bookmark(m.id)}</td></tr>`).join("")}</tbody></table>`
    : `<div id="empty">${current === "saved" && !saved.size ? 'Bookmark an incident to keep it here. <a href="#library">Browse the library</a>' : 'No matching incidents. <button id="clear">Clear filters</button>'}</div>`;
}
function library() {
  page.innerHTML =
    (current === "saved"
      ? ""
      : `<section class="hero">
 <div><div class="eyebrow">${icon("activity")} Awesome Data Engineering Incidents</div>
 <h1>Your pipeline succeeded.<br><span>Your data is wrong.</span></h1>
 <p>What happens next? Investigate the evidence, fix the fault<br class="wide"> and prove the data is right.</p></div>
 <a class="feature" href="#on-call"><img src="transfer.svg" alt=""><div class="eyebrow"><span class="pulse"></span>On call &nbsp; / &nbsp; 08:45 AM</div>
 <h2>One region is missing.</h2><p>4 files received. 250 rows short.</p><span class="cta">Start investigation ${icon("arrow-right")}</span></a></section>`) +
    `<div class="split ${current === "saved" ? "back" : ""}"><div class="row"><h2>${current === "saved" ? "Bookmarks" : "Incident library"}</h2><span id="matches" class="count" aria-live="polite"></span></div><div class="row progress-text"><progress aria-label="Progress" max="${all.length}" value="${done.size}"></progress>${done.size} of ${all.length} solved</div></div>
 <div class="options"><label class="search">${icon("search")}<input id="query" type="search" aria-label="Search incidents" placeholder="Search incidents, tools or symptoms…" value="${esc(filters.q || "")}"><kbd>/</kbd></label>
 ${dropdown(
   "tech",
   "Technology",
   index.technologies.filter((t) =>
     all.some((m) => m.technologies.includes(t)),
   ),
 )}
 ${dropdown(
   "level",
   "Difficulty",
   index.difficulty.filter((t) => all.some((m) => m.difficulty === t)),
 )}
 ${dropdown(
   "sev",
   "Severity",
   Object.entries(index.severity)
     .map(([id, label]) => id + " " + label)
     .filter((x) => all.some((m) => x.startsWith(m.severity))),
 )}
 ${dropdown(
   "cat",
   "Category",
   index.categories.filter((t) => all.some((m) => category(m).includes(t))),
 )}</div><div id="list" class="tablebox"></div>`;
  rows();
  $("#query").oninput = (e) => {
    filters.q = e.target.value;
    rows();
  };
  page.querySelectorAll("select").forEach(
    (el) =>
      (el.onchange = () => {
        filters[el.dataset.key] = el.value;
        rows();
      }),
  );
}
function snippet(text, title = "SQL", sql = true) {
  let i = snips.push(text) - 1;
  return `<div class="snippet"><div class="split"><span class="tiny">${title}</span><button class="plain" data-copy="${i}">${icon("copy")} Copy</button></div><pre tabindex="0"><code>${sql ? highlight.highlight(text, { language: "sql" }).value : esc(text)}</code></pre></div>`;
}
function result(r) {
  return `<div class="scroll" tabindex="0"><table><thead><tr>${r.columns.map((x) => "<th>" + esc(x) + "</th>").join("")}</tr></thead><tbody>${r.rows.map((row) => "<tr>" + row.map((x) => "<td>" + esc(x) + "</td>").join("") + "</tr>").join("")}</tbody></table>${!r.rows.length ? "No rows" : r.more ? "First 100 rows" : ""}</div>`;
}
function top(m, shift = false) {
  return `<div class="split"><a href="#library" class="back">${icon("arrow-left")} Incident library</a><div class="row">${bookmark(m.id)}<button id="share" class="plain">${icon("share-2")} Copy link</button></div></div>
 <div class="detail"><div class="labels"><span class="caseid">${m.id}</span>${severity(m)} ${level(m)} ${duration(m)}<span class="tiny">Simulation</span></div>
 <h1>${shift ? "You’re On Call · 08:45 AM" : esc(m.title)}</h1><p>${esc(m.context)}</p></div>
 <div class="flow" role="group" aria-label="Data flow">${m.flow.map((x) => "<span>" + esc(x) + "</span>").join(icon("arrow-right"))}</div>`;
}
function hints(m) {
  let i = 0;
  $("#hint").onclick = () => {
    const li = document.createElement("p");
    li.textContent = m.hints[i++];
    $("#tips").append(li);
    if (i === m.hints.length) $("#hint").hidden = true;
  };
}
const tips = () =>
  `<div class="panel"><h3>Need a lead?</h3><div id="tips" aria-live="polite"></div><button id="hint">${icon("lightbulb")} Next hint</button></div>`;
function detail(m) {
  const s = m.sql,
    r = m.before;
  page.innerHTML =
    top(m) +
    `<div class="columns"><div class="stack">
 <section class="panel"><h2>Incident brief</h2><p><strong>Expected</strong> &nbsp;${esc(m.expected)}</p><p><strong>Observed</strong> &nbsp;${esc(m.symptom)}</p><p class="alert">${esc(m.impact)}</p>
 ${m.id === "DE-006" ? '<a class="cta" href="#on-call">Take the on-call shift →</a>' : ""}</section>
 <details><summary>Inspect the inputs and broken pipeline</summary>${snippet(s.data, "Synthetic input")}${snippet(s.broken, "Faulty job")}</details>
 <section class="panel"><h2>SQL playground</h2><p>${esc(m.question)}</p><p>Query <code>live</code> or inspect inputs above. Each run starts with fresh synthetic data in DuckDB-Wasm.</p>
 <textarea aria-label="SQL query" spellcheck="false">${esc(s.diagnose)}</textarea>
 <div class="actions"><button class="cta" id="run">${icon("play")} Run SQL</button><button id="copySql">${icon("copy")} Copy SQL</button></div>
 <div id="answer" role="status"></div>
 <details><summary>Compare with the lab evidence</summary>${result(r)}</details></section>
 <details id="solution"><summary>Reveal root cause and recovery</summary>
 <p>${esc(m.finding)} ${esc(m.cause)}</p><p>${esc(m.repair)}</p>
 ${snippet(s.solution, "Correction")}${snippet(s.recovery, "Replay inside transaction")}${snippet(s.verify, "Validation")}
 <p>${esc(m.prevent)} ${esc(m.tradeoff)}</p><button class="cta" id="verify">Run repair twice and verify</button><div id="proof" role="status"></div></details></div>
 <aside class="stack">${tips()}<div class="panel"><h3>Run locally</h3>${snippet(["reproduce", "diagnose", "recover", "verify"].map((c) => "incident-lab " + c + " " + m.id).join("\n"), "Terminal", false)}
 <p>${m.technologies.join(" · ")}</p><p>${category(m).join(" · ")}</p><a href="${esc(m.reference)}">Official documentation ↗</a></div>
 <div class="panel"><h3>Related incidents</h3>${m.related.map((k) => `<p><a href="#${k}">${k} · ${esc(cases[k].title)}</a></p>`).join("")}</div></aside></div>`;
  hints(m);
  const seed = [s.data, init, s.broken].join("\n");
  $("#run").onclick = () =>
    execute($("#run"), $("#answer"), seed, $("textarea").value);
  $("#copySql").onclick = () => copy($("textarea").value);
  $("#verify").onclick = () =>
    execute(
      $("#verify"),
      $("#proof"),
      seed + "\n" + [s.solution, s.recovery, s.solution, s.recovery].join("\n"),
      `SELECT (SELECT * FROM (${s.verify.replace(/;$/, "")})) AND NOT EXISTS (${diff}) AND NOT EXISTS (${guard})`,
      m,
    );
}
async function execute(btn, out, seed, sql, m) {
  btn.disabled = true;
  out.textContent = "Starting a local SQL worker…";
  try {
    const r = await query(seed, sql);
    if (m) {
      if (r.rows[0][0] !== "true") throw Error("Verification failed");
      out.textContent =
        "Business checks passed after two repairs. All rows match and history is intact.";
      complete(m.id);
    } else out.innerHTML = result(r);
  } catch (e) {
    out.textContent = e.message;
  } finally {
    btn.disabled = false;
  }
}
async function copy(value) {
  try {
    await navigator.clipboard.writeText(value);
    notify("Copied");
  } catch {
    notify("Clipboard unavailable. Select the text to copy it.");
  }
}
page.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.save) {
    const id = b.dataset.save;
    if (saved.has(id)) saved.delete(id);
    else saved.add(id);
    set("saved", [...saved]);
    $("#total").textContent = saved.size;
    if (current === "saved") rows();
    else {
      b.outerHTML = bookmark(id);
      page
        .querySelector('[data-save="' + id + '"]')
        .focus({ preventScroll: true });
    }
  } else if (b.id === "share") copy(location.href);
  else if (b.dataset.copy) copy(snips[b.dataset.copy]);
  else if (b.id === "clear") {
    filters = {};
    library();
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "/" && $("#query") && e.target.tagName !== "INPUT") {
    e.preventDefault();
    $("#query").focus();
  }
});
function render() {
  const key = location.hash.slice(1);

  current =
    Object.hasOwn(cases, key) || ["saved", "on-call"].includes(key)
      ? key
      : "library";
  document.querySelectorAll("nav a").forEach((a) => {
    a.removeAttribute("aria-current");
    if (a.hash.slice(1) === (cases[current] ? "library" : current))
      a.setAttribute("aria-current", "page");
  });
  $("#total").textContent = saved.size;
  snips = [];
  if (cases[current]) detail(cases[current]);
  else if (current === "on-call") shift(cases["DE-006"]);
  else library();
  document.title =
    (cases[current]?.title || page.querySelector("h1,h2").textContent) +
    " · Incident Lab";
  page.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
document.querySelector(".skip").onclick = (e) => {
  e.preventDefault();
  page.focus();
};
window.onhashchange = render;
render();
function shift(m) {
  const r = m.before,
    a = m.after;
  const evidence = [
    [
      "Orchestration logs",
      "08:10  wait_for_files   4 / 4  SUCCESS\n08:12  load_sales      " +
        r.actual +
        " rows  SUCCESS\n08:13  publish         SUCCESS\n\nNo row-count check ran.",
    ],
    [
      "Source file sizes",
      Object.entries(files)
        .map(([key, v]) => key + ".csv   " + v + " bytes")
        .join("\n"),
    ],
    [
      "Source row counts",
      Object.entries(source)
        .map(([key, v]) => key + "   " + v + " records")
        .join("\n"),
    ],
    [
      "Warehouse partitions",
      r.rows.map(([k, , v]) => k + "   " + v + " rows").join("\n"),
    ],
    [
      "Historical volumes",
      historyRows.map(([day, v]) => day + "   " + v + " West sales").join("\n"),
    ],
    [
      "Transformation logic",
      m.sql.broken.slice(m.sql.broken.indexOf("INSERT")) +
        "\nNo region predicate or join.",
    ],
    [
      "Incremental watermark",
      "Previous complete date  D−2\nRequested date          D−1\nAll four objects belong to D−1.",
    ],
    [
      "Additional evidence",
      "West.csv · first lines\n" +
        header +
        "\n[End of file]\n\nControl manifest expects 250 sales.",
    ],
  ];
  const seen = new Set();
  page.innerHTML =
    top(m, true) +
    `<section class="stats"><div><small>Airflow</small><b class="good">SUCCESS</b></div><div><small>Files received</small><b>${Object.keys(files).length} of 4</b></div><div><small>Loaded / expected</small><b>${r.actual} / 1,000</b></div><div><small>Missing rows</small><b class="alert">${r.differences}</b></div></section>
 <div class="columns"><div class="stack"><section class="panel"><div class="split"><h2>Inspect evidence</h2><span class="tiny" id="seen">0 / 8</span></div>
 <p>${esc(m.question)}</p>
 ${evidence.map(([title], i) => `<button class="pick" aria-pressed="false" data-step="${i}">${icon(["terminal", "files", "list-filter", "database", "chart-no-axes-column", "code-xml", "clock-3", "book-open"][i])} ${title}<span class="checked"></span></button>`).join("")}</section>
 ${tips()}</div>
 <aside class="stack"><div class="panel" aria-live="polite"><h3 id="lead">Shift notes</h3><div class="log" id="notes">Choose a check to inspect its result. All evidence in this drill is simulated.</div></div>
 <section class="panel"><h2>Choose a recovery</h2><p>Check the source before publishing.</p>
 <button class="pick" data-act="retry">Retry the same load</button>
 <button class="pick" data-act="zero">Report zero sales for West</button>
 <button class="pick" data-act="replace">Replace West and replay the day</button>
 <div id="feedback" role="status"></div></section>
 <a href="#DE-006">Open the SQL investigation →</a></aside></div>`;
  hints(m);
  const out = $("#feedback");
  document.querySelectorAll("[data-step]").forEach(
    (b) =>
      (b.onclick = () => {
        const i = Number(b.dataset.step);
        seen.add(i);
        $("#seen").textContent = seen.size + " / 8";
        document
          .querySelectorAll("[data-step]")
          .forEach((t) => t.setAttribute("aria-pressed", String(t === b)));
        b.querySelector("span").textContent = "✓";
        $("#lead").textContent = evidence[i][0];
        $("#notes").textContent = evidence[i][1];
        if (matchMedia("(max-width: 780px)").matches)
          b.after($("#lead").parentElement);
        else page.querySelector("aside").prepend($("#lead").parentElement);
      }),
  );
  document.querySelectorAll("[data-act]").forEach(
    (b) =>
      (b.onclick = () => {
        if (b.dataset.act === "retry")
          out.textContent =
            "The input is unchanged. A replacement load still publishes only " +
            r.actual +
            " rows.";
        else if (b.dataset.act === "zero")
          out.textContent =
            "The manifest expects sales in West. Request confirmation before recording a zero.";
        else if (!seen.has(2) && !seen.has(7))
          out.textContent =
            "First confirm that rows are missing in the source. Inspect row counts or open the additional evidence.";
        else {
          complete(m.id);
          document
            .querySelectorAll("[data-act]")
            .forEach((t) => (t.disabled = true));
          out.innerHTML = `<h3 class="good">Replay verified</h3><p>${esc(m.cause)}</p>${result(
            {
              columns: ["Sales", "Before", "After"],
              rows: [
                ["Loaded", r.actual, a.actual],
                ["Missing", r.differences, a.differences],
              ],
            },
          )}<p>Simulation based on the local lab replay. ${esc(m.prevent)}</p><button id="restart">Restart shift</button>`;
          $("#restart").onclick = () => {
            shift(m);
            page.focus();
            window.scrollTo(0, 0);
          };
        }
      }),
  );
}
