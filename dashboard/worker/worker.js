// Bot dashboard Worker (Cloudflare Workers free plan).
// Static files in ../app are served by Cloudflare directly; they hold no data.
// This script answers /api/*: a password login that sets a signed cookie, and the data,
// which the GitHub workflow writes into the KV namespace after every bot pass.
// No GitHub key reaches the browser. An Alpaca market-data key may be set as a Worker secret (APCA_API_KEY_ID,
// APCA_API_SECRET_KEY) for /api/quotes: latest trade prices only, for signed-in viewers, never sent to the browser.

const COOKIE = "bot_session";
const DAYS = 60;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/login" && req.method === "POST") return login(req, env);
    if (url.pathname === "/api/logout" && req.method === "POST") return json({ ok: true }, 200, { "Set-Cookie": cookie("", 0) });
    if (url.pathname === "/api/data" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      const body = await env.DATA.get("latest");
      if (!body) return json({ error: "no data yet" }, 404);
      return new Response(body, { headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...SECURITY } });
    }
    // IBKR paper live view (docs/ibkr.md): the server's watcher pushes a snapshot on every order, fill or decision.
    if (url.pathname === "/api/ibkr" && req.method === "POST") return ibkrPush(req, env);
    if (url.pathname === "/api/ibkr" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      const body = await env.DATA.get("ibkr");
      if (!body) return json({ error: "no data yet" }, 404);
      return new Response(body, { headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...SECURITY } });
    }
    // Server page extras: the Alpaca jobs' last runs and any server alert that is open right now.
    if (url.pathname === "/api/server" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      const [jobs, health, gh, days] = await Promise.all(["jobs", "health", "ghmin", "healthlog"].map((k) => env.DATA.get(k)));
      return json({ jobs: JSON.parse(jobs || "{}"), alerts: JSON.parse(health || "{}"), github: JSON.parse(gh || "null"),
                    days: JSON.parse(days || "{}") }, 200, { "Cache-Control": "no-store" });
    }
    // The trading server's Alpaca pass and post-day jobs (docs/server-jobs.md), all with the server's push token.
    if (url.pathname === "/api/push/dashboard" && req.method === "POST") return serverPush(req, env, "dashboard");
    if (url.pathname === "/api/push/jobs" && req.method === "POST") return serverPush(req, env, "jobs");
    if (url.pathname === "/api/push/alert" && req.method === "POST") return serverPush(req, env, "alert");
    // Server page history: what the recorder tracked each day + the research loop's findings (pushed when they change).
    if (url.pathname === "/api/push/history" && req.method === "POST") return serverPush(req, env, "history");
    if (url.pathname === "/api/history" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      const body = await env.DATA.get("history");
      if (!body) return json({ error: "no data yet" }, 404);
      return new Response(body, { headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...SECURITY } });
    }
    // Ticker panel chart: one recorded day of per-stock minute series (price, volume, pressure). Stored and served
    // as text without parsing (about 2 MB a day), kept 120 days.
    if (url.pathname === "/api/push/tape" && req.method === "POST") {
      if (!env.IBKR_PUSH_TOKEN) return json({ error: "IBKR_PUSH_TOKEN not set" }, 503);
      const m = (req.headers.get("Authorization") || "").match(/^Bearer (.+)$/);
      if (!m || !same(await hmac("push", m[1]), await hmac("push", env.IBKR_PUSH_TOKEN))) return json({ error: "bad token" }, 403);
      const date = url.searchParams.get("date") || "";
      if (!/^20\d\d-\d\d-\d\d$/.test(date)) return json({ error: "date" }, 400);
      const body = await req.text();
      if (body.length > 15000000) return json({ error: "too big" }, 413);
      if (!body.startsWith('{"date":"' + date + '"')) return json({ error: "not a tape day" }, 400);
      await env.DATA.put("tape:" + date, body, { expirationTtl: 120 * 86400 });
      return json({ ok: true });
    }
    if (url.pathname === "/api/tape" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      const date = url.searchParams.get("date") || "";
      if (!/^20\d\d-\d\d-\d\d$/.test(date)) return json({ error: "date" }, 400);
      const body = await env.DATA.get("tape:" + date, "stream");
      if (!body) return json({ error: "no chart data for this day" }, 404);
      return new Response(body, { headers: { "Content-Type": "application/json", "Cache-Control": "private, max-age=3600", ...SECURITY } });
    }
    // The kill switch (docs/overseer.md): starts the "Bot control" workflow, which writes the halt file every bot reads.
    if (url.pathname === "/api/control" && req.method === "POST") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      return control(req, env);
    }
    // Live prices for the switcher account's open positions (James, 9 Dec 2026): read-only, at most 25 symbols.
    if (url.pathname === "/api/quotes" && req.method === "GET") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      return quotes(url, env);
    }
    if (url.pathname.startsWith("/api/")) return json({ error: "not found" }, 404);
    return env.ASSETS.fetch(req);
  },

  // Cron (wrangler.toml [triggers]): start one pass of the paper trader every 15 minutes in US hours.
  // GitHub's own schedule is unreliable, so this asks GitHub to run the workflow by hand instead.
  async scheduled(event, env, ctx) {
    // The after-close cron starts the post-day analyst instead (docs/post-day-analysis.md).
    const t = new Date(event.scheduledTime);
    const analyst = t.getUTCMinutes() === 20 && [20, 21, 22].includes(t.getUTCHours());   // the "20 20,21,22" cron in wrangler.toml
    // 22:20 UTC is only the fallback check for a server post-day run that failed or never came (docs/server-jobs.md)
    if (analyst && t.getUTCHours() === 22) {
      let why = null;
      try { why = serverCovers(JSON.parse((await env.DATA.get("jobs")) || "null"), "post-day-analysis.yml", event.scheduledTime, true); }
      catch (e) { why = `server jobs check failed (${e})`; }
      if (why) { console.log(`skip post-day-analysis.yml (late check): ${why}`); return; }
    }
    // The cron fires at both 20:20 and 21:20 UTC so one of them is 16:20 New York in summer and in winter. The other
    // one is an hour early (before the close) or an hour late (a second run): only the 16:20 New York one goes ahead.
    if (analyst && t.getUTCHours() !== 22 && Math.abs(nyClock(event.scheduledTime).min - (16 * 60 + 20)) > 10) {
      console.log(`skip post-day-analysis.yml (${event.cron}): not 16:20 New York`);
      return;
    }
    if (event.cron.startsWith("1,6,11,")) {
      // every 5 minutes, all week: the server health check; the trader only on its old :01/:16/:31/:46 slots
      ctx.waitUntil(serverHealth(env, event.scheduledTime));
      if (![1, 16, 31, 46].includes(t.getUTCMinutes())) return;
    }
    if (!analyst && !inTradingWindow(event.scheduledTime)) {
      console.log(`skip paper-trader.yml (${event.cron}): outside 09:00-16:00 New York`);
      return;
    }
    ctx.waitUntil(runWorkflow(env, event.cron, analyst ? "post-day-analysis.yml" : "paper-trader.yml", event.scheduledTime));
  },
};

const REPO = "apoc101/TRADING-BOT-IBKR";
const DASHBOARD_URL = "https://bot-dashboard.apocf1modding.workers.dev";

// ---- server health (James, 10 Dec 2026: the IB Gateway was down from midnight New York into the afternoon and
// nobody noticed). The server's watcher pushes a snapshot to KV "ibkr" at least every 3 min in US hours, 10 min while
// the recorder records, 30 min otherwise; it can only push while the Gateway answers. So a stale snapshot means the
// Gateway, the watcher or the whole server is down; the snapshot's recorder part says whether the recorder streams.
// A problem that lasts 10+ minutes opens a GitHub issue (GitHub emails James) through the "Server alert" workflow;
// the issue is closed with a note when it clears. The server restarts a dead Gateway itself after 20 minutes
// (deploy/server/sync.sh), so most alerts should clear on their own soon after.
function nyClock(ms) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour12: false,
    weekday: "short", hour: "2-digit", minute: "2-digit" }).formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  return { weekday: p.weekday, min: (Number(p.hour) % 24) * 60 + Number(p.minute) };
}

export const ACTIONS_LIMIT = 2000;     // GitHub's free Actions minutes a month for a private repository's owner
// US regular hours by New York's clock, 15 minutes after the open (the watcher reports every 3 minutes then)
export function marketHours(now) {
  const ny = nyClock(now);
  return !["Sat", "Sun"].includes(ny.weekday) && ny.min >= 9 * 60 + 45 && ny.min < 16 * 60;
}

// extra = { jobs (KV "jobs"), gh (KV "ghmin") }: the server's own jobs and the GitHub minutes reading.
export function healthFindings(snap, now, extra = {}) {
  const ny = nyClock(now);
  const weekday = !["Sat", "Sun"].includes(ny.weekday);
  const recording = weekday && ny.min >= 4 * 60 + 10 && ny.min < 20 * 60;       // recorder hours, 10 min grace
  const reset = ny.min >= 23 * 60 + 40 || ny.min < 75;                        // IBKR's nightly Gateway reset
  const out = {};
  const at = snap && Date.parse(snap.at);
  const age = at ? Math.round((now - at) / 60000) : null;
  // In regular US hours the watcher reports every 3 minutes, so 15 silent minutes is five missed reports and is
  // alerted at once (James, 12 Dec 2026); us_hours says the watcher itself counted the day as a market day.
  const limit = marketHours(now) && snap && snap.us_hours ? 14 : recording ? 20 : reset ? 90 : 50;
  Object.assign(out, jobFindings(extra.jobs, now, ny, weekday), usageFindings(extra.gh));
  const rt = snap && snap.server && snap.server.restore;
  if (rt && rt.ok === false)
    out.backup_restore_failed = `The monthly restore test of the recordings backup failed for ${rt.day || "a day"}: `
      + `${(rt.problems || []).slice(0, 2).join("; ") || "no detail"}. It runs again with tonight's backup.`;
  if (age === null || age > limit) {
    out.server_silent = `The trading server has not reported for ${age ?? "?"} minutes, so IB Gateway, the watcher or `
      + "the server itself is down. The server restarts a dead Gateway by itself after 20 minutes; if this stays open, "
      + "it needs a look.";
    return out;
  }
  const r = snap.recorder;
  if (recording && r) {
    const tick = r.last_tick_age_s ?? 0;
    if (r.state !== "recording" || r.connected === false || tick > 900)
      out.recorder_down = `The order-flow recorder is not recording (state ${r.state}, connected ${r.connected}, `
        + `last tick ${Math.round(tick / 60)} min ago) during its 04:00-20:00 New York hours.`;
    const rth = ny.min >= 9 * 60 + 40 && ny.min < 16 * 60;                     // regular hours, 10 min grace
    const fresh = (r.status_age_s ?? 0) < 600;
    if (rth && fresh && !out.recorder_down && !r.competing_session) {
      if (typeof r.l1_rows_per_min === "number" && r.l1_rows_per_min < 100)
        out.recorder_thin = `The order-flow recorder is connected but only ${r.l1_rows_per_min} quote rows a minute `
          + "are arriving in regular hours (hundreds to thousands is normal), so today's recording has a hole.";
      else if ((r.streaming ?? 99) < 45 || (r.line_refused ?? 0) > 15)
        out.recorder_few_names = `The order-flow recorder is streaming only ${r.streaming} names `
          + `(${r.line_refused ?? 0} refused for lack of IBKR data lines; 55 to 68 is normal with 3 Level 2 books).`;
    }
    if (r.competing_session)
      out.competing_session = "A live IBKR login (TWS, IBKR Mobile or the IBKR website) is taking the market data, "
        + "so the recorder gets nothing. Log out of it (click Log out on the website).";
  }
  return out;
}

// The server's own jobs (docs/server-jobs.md). Only when the server is the one running them ("primary"): then a
// stopped job means no trading pass or no post-day analysis, and the GitHub fallback costs Actions minutes.
export function jobFindings(jobs, now, ny = nyClock(now), weekday = !["Sat", "Sun"].includes(ny.weekday)) {
  const out = {};
  if (!jobs || !weekday) return out;
  const modes = serverModes(jobs);
  const age = (x) => (x && x.finished_at ? Math.round((now - Date.parse(x.finished_at)) / 60000) : null);
  if (modes.pass === "primary" && ny.min >= 9 * 60 + 25 && ny.min < 16 * 60 + 5) {
    const a = age(jobs.pass);
    if (a === null || a > 35)
      out.pass_stale = `The trading server's 15-minute pass has not reported for ${a ?? "?"} minutes (it reports after `
        + "every run). GitHub takes over the missed slots, which uses Actions minutes; the server job needs a look.";
    else if (jobs.pass.ran && jobs.pass.outcome && jobs.pass.outcome !== "success")
      out.pass_failing = `The trading server's last 15-minute pass ended as "${jobs.pass.outcome}".`;
  }
  if (modes.postday === "primary" && ny.min >= 18 * 60) {
    const d = jobs.postday || {};
    const today = d.finished_at && nyDay(Date.parse(d.finished_at)) === nyDay(now);
    if (!today)
      out.postday_missing = "The trading server's post-day analysis has not reported today (it starts at 16:20 New York).";
    else if (d.ran && d.outcome && d.outcome !== "success")
      out.postday_failing = `The trading server's post-day analysis ended as "${d.outcome}" today.`;
  }
  return out;
}

export function usageFindings(gh) {
  const out = {};
  if (gh && typeof gh.minutes === "number" && gh.minutes >= 0.9 * ACTIONS_LIMIT)
    out.actions_minutes = `GitHub Actions has used ${Math.round(gh.minutes)} of the ${ACTIONS_LIMIT} free minutes this month. `
      + "When they run out, every GitHub workflow stops until the 1st: the fallback trading pass, tests and dashboard deploys.";
  return out;
}

// GitHub Actions minutes used this month across the account (billing usage API; the token needs the "Plan: read"
// account permission), read at most once an hour and kept in KV "ghmin". Without the permission the reading says
// so and carries this repository's run count instead.
export function actionsMinutes(usage) {
  let m = 0;
  for (const u of (usage && usage.usageItems) || [])
    if (/actions/i.test(u.product || "") && /minute/i.test(u.unitType || "")) m += Number(u.quantity) || 0;
  return Math.round(m);
}
async function ghMinutes(env, now) {
  try {
    const cur = JSON.parse((await env.DATA.get("ghmin")) || "null");
    if (cur && now - Date.parse(cur.at) < 55 * 60000) return cur;
    if (!env.GH_ACTIONS_TOKEN) return cur;
    const t = new Date(now), y = t.getUTCFullYear(), mo = t.getUTCMonth() + 1;
    const h = { Authorization: `Bearer ${env.GH_ACTIONS_TOKEN}`, Accept: "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bot-dashboard-health" };
    const out = { at: new Date(now).toISOString(), month: `${y}-${String(mo).padStart(2, "0")}`, limit: ACTIONS_LIMIT, minutes: null, runs: null };
    const r = await fetch(`https://api.github.com/users/${REPO.split("/")[0]}/settings/billing/usage?year=${y}&month=${mo}`, { headers: h });
    if (r.ok) out.minutes = actionsMinutes(await r.json());
    else out.error = `HTTP ${r.status}`;
    const q = await fetch(`https://api.github.com/repos/${REPO}/actions/runs?per_page=1&created=%3E%3D${out.month}-01`, { headers: h });
    if (q.ok) out.runs = (await q.json()).total_count ?? null;
    await env.DATA.put("ghmin", JSON.stringify(out));
    return out;
  } catch (e) {
    console.log(`GitHub minutes check failed: ${e}`);
    return null;
  }
}

async function serverHealth(env, now) {
  try {
    const snap = JSON.parse((await env.DATA.get("ibkr")) || "null");
    const jobs = JSON.parse((await env.DATA.get("jobs")) || "null");
    const gh = await ghMinutes(env, now);
    const found = healthFindings(snap, now, { jobs, gh });
    const state = JSON.parse((await env.DATA.get("health")) || "{}");
    let changed = false;
    for (const [key, msg] of Object.entries(found)) {
      const s = state[key] || (changed = true, state[key] = { since: now, issued: false });
      if (!s.issued && ((key === "server_silent" && marketHours(now)) || now - s.since >= 9 * 60 * 1000)) {          // held for two checks
        if (await sendAlert(env, "open", key, msg)) { s.issued = true; changed = true; }
      }
    }
    for (const key of Object.keys(state)) {
      if (found[key]) continue;
      if (!state[key].issued || (await sendAlert(env, "close", key, ""))) { delete state[key]; changed = true; }
    }
    if (changed) await env.DATA.put("health", JSON.stringify(state));     // KV writes only on a change
    // the Health page's day strip: which alerts were open on each New York day (35 days; written on a change only)
    const log = JSON.parse((await env.DATA.get("healthlog")) || "{}"), dk = nyDay(now), cur = log[dk] || [];
    const add = Object.keys(state).filter((k) => state[k].issued && !cur.includes(k));
    if (!log[dk] || add.length) {
      log[dk] = cur.concat(add);
      for (const k of Object.keys(log).sort().slice(0, -35)) delete log[k];
      await env.DATA.put("healthlog", JSON.stringify(log));
    }
  } catch (e) {
    console.log(`server health check failed: ${e}`);
  }
}

// An alert goes out two ways and counts as sent if either works: an email straight from the Worker (Resend, needs
// the secrets RESEND_API_KEY and ALERT_EMAIL; no GitHub Actions minutes, so it still works when those run out) and
// the "Server alert" workflow, which opens or closes a GitHub issue (GitHub then emails).
async function sendAlert(env, action, key, message) {
  const [mail, flow] = await Promise.all([
    alertEmail(env, action, key, message).catch((e) => (console.log(`alert email failed: ${e}`), false)),
    alertWorkflow(env, action, key, message).catch((e) => (console.log(`alert workflow failed: ${e}`), false)),
  ]);
  return mail || flow;
}

async function alertEmail(env, action, key, message) {
  if (!env.RESEND_API_KEY || !env.ALERT_EMAIL) return false;
  const what = key.replace(/_/g, " ");
  const text = action === "open"
    ? `${message}\n\nChecked every 5 minutes by the dashboard. You get one more email when it clears.\n${DASHBOARD_URL}`
    : `Cleared: ${what} is back to normal.\n${DASHBOARD_URL}`;
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: env.ALERT_FROM || "Trading server <onboarding@resend.dev>", to: [env.ALERT_EMAIL],
                           subject: action === "open" ? `Server alert: ${what}` : `Cleared: ${what}`, text }),
  });
  console.log(`alert email ${action} ${key}: HTTP ${r.status}`);
  return r.ok;
}

async function alertWorkflow(env, action, key, message, kind = "server") {
  if (!env.GH_ACTIONS_TOKEN) { console.log(`GH_ACTIONS_TOKEN not set; ${action} ${key} not sent`); return false; }
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/server-alert.yml/dispatches`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.GH_ACTIONS_TOKEN}`, Accept: "application/vnd.github+json", "Content-Type": "application/json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bot-dashboard-health" },
    body: JSON.stringify({ ref: "main", inputs: { action, key, message: message.slice(0, 900), kind } }),
  });
  console.log(`server alert ${action} ${key}: HTTP ${r.status}`);
  return r.ok;
}

async function runWorkflow(env, cron, workflow, scheduledTime = Date.now()) {
  if (!env.GH_ACTIONS_TOKEN) { console.log(`GH_ACTIONS_TOKEN not set; ${workflow} not started`); return; }
  try {
    const why = serverCovers(JSON.parse((await env.DATA.get("jobs")) || "null"), workflow, scheduledTime);
    if (why) { console.log(`skip ${workflow} (${cron}): ${why}`); return; }
  } catch (e) {
    console.log(`server jobs check failed (${e}); starting ${workflow} on GitHub`);
  }
  const gh = (path, init = {}) => fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${workflow}${path}`, {
    ...init,
    headers: { Authorization: `Bearer ${env.GH_ACTIONS_TOKEN}`, Accept: "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bot-dashboard-cron", ...(init.headers || {}) },
  });
  // Skip only if a run already started after the bar this pass is for had closed: that run has seen it.
  // A run that started earlier (e.g. GitHub's own late cron at :29) has not, so this pass still goes
  // (a running pass makes it queue behind, not clash). On 3 Dec a late GitHub run at 14:29 New York
  // made the old "anything in the last 6 minutes" rule skip the 14:31 pass and the 14:15 bar was never checked.
  const r = await gh("/runs?per_page=1");
  if (r.ok) {
    const last = (await r.json()).workflow_runs?.[0];
    if (last && Date.parse(last.created_at) >= coveredFrom(workflow, scheduledTime)) {
      console.log(`skip ${workflow} (${cron}): run ${last.id} ${last.status}, started ${last.created_at}`);
      return;
    }
  }
  const d = await gh("/dispatches", { method: "POST", body: JSON.stringify({ ref: "main" }), headers: { "Content-Type": "application/json" } });
  console.log(`dispatch ${workflow} (${cron}): HTTP ${d.status}${d.ok ? "" : " " + (await d.text()).slice(0, 200)}`);
}

// ---- the trading server runs the Alpaca pass and the post-day analysis (docs/server-jobs.md) ----------------------
// Each server run ends with a heartbeat (POST /api/push/jobs, kept in KV "jobs"). While the server's pass is "primary"
// and has reported in the last 35 minutes, GitHub is not started: the server is doing the job. If it goes quiet (two
// missed passes), GitHub takes over again by itself. Shadow runs never stand GitHub down.
// The decision uses the server's report from its PREVIOUS run (at least ~14 minutes old), never a race with the run
// starting this minute: KV reads can lag a fresh write by up to a minute. The server reports after every run, including
// a check-in at 08:46 New York before the first pass, so a report under 20 minutes old means it is doing the passes.
// One missed pass and GitHub runs the next slot. The only overlap left is the slot in which a server that was down
// comes back; the overseer's broker-against-records check would catch a double order.
export const SERVER_QUIET_MIN = 20;
function serverModes(jobs) {           // the modes the server reported last (from whichever job reported last)
  const p = (jobs && jobs.pass) || {}, d = (jobs && jobs.postday) || {};
  const t = (x) => Date.parse(x.finished_at || 0) || 0;
  return (t(d) > t(p) ? d.modes : p.modes) || p.modes || {};
}
export function serverPrimary(jobs, want) {
  return serverModes(jobs)[want] === "primary";
}
const nyDay = (ms) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date(ms));
export function serverCovers(jobs, workflow, now, late = false) {
  const want = workflow === "paper-trader.yml" ? "pass" : workflow === "post-day-analysis.yml" ? "postday" : null;
  if (!want || !jobs || !serverPrimary(jobs, want)) return late ? "no late post-day check unless the server runs it" : null;
  const age = (x) => (x && x.finished_at ? (now - Date.parse(x.finished_at)) / 60000 : Infinity);
  const pass = age(jobs.pass);
  if (want === "pass") {
    return pass >= 0 && pass < SERVER_QUIET_MIN ? `the trading server runs the pass (last report ${Math.round(pass)} min ago)` : null;
  }
  // post-day: the server runs it at 16:20 New York. GitHub runs it only if the server's run failed or never came.
  const d = jobs.postday || {};
  const doneToday = d.finished_at && nyDay(Date.parse(d.finished_at)) === nyDay(now);
  if (doneToday) return d.outcome === "success" || d.ran === false ? "the post-day analysis was done on the trading server today" : null;
  if (nyClock(now).min < 16 * 60 + 15) return "the trading server runs the post-day analysis at 16:20 New York";
  // at 16:20 itself the server's run is just starting: stand down while its passes were reporting
  if (nyClock(now).min < 16 * 60 + 30 && pass >= 0 && pass < 45) return "the trading server is starting the post-day analysis";
  return null;
}

const ALERT_KEY = /^[A-Za-z0-9_.:-]{1,80}$/;
async function serverPush(req, env, what) {
  if (!env.IBKR_PUSH_TOKEN) return json({ error: "IBKR_PUSH_TOKEN not set" }, 503);
  const m = (req.headers.get("Authorization") || "").match(/^Bearer (.+)$/);
  if (!m || !same(await hmac("push", m[1]), await hmac("push", env.IBKR_PUSH_TOKEN))) return json({ error: "bad token" }, 403);
  const body = await req.text();
  if (body.length > (what === "dashboard" ? 20000000 : what === "history" ? 15000000 : 20000)) return json({ error: "too big" }, 413);
  let b;
  try { b = JSON.parse(body); } catch { return json({ error: "not JSON" }, 400); }
  if (what === "dashboard") {
    await env.DATA.put("latest", body);              // the same key the GitHub runs write (tradebot.dashboard.build)
    return json({ ok: true });
  }
  if (what === "history") {
    if (!b || typeof b !== "object" || !("history" in b)) return json({ error: "history missing" }, 400);
    await env.DATA.put("history", body);
    return json({ ok: true });
  }
  if (what === "jobs") {
    if (!["pass", "postday"].includes(b.job)) return json({ error: "job must be pass or postday" }, 400);
    const jobs = JSON.parse((await env.DATA.get("jobs")) || "{}");
    jobs[b.job] = { mode: String(b.mode || ""), ran: !!b.ran, outcome: String(b.outcome || ""), modes: b.modes || {},
                    finished_at: String(b.finished_at || new Date().toISOString()), duration_s: b.duration_s ?? null };
    await env.DATA.put("jobs", JSON.stringify(jobs));
    return json({ ok: true });
  }
  // what === "alert": the overseer on the server has no GitHub token, so its issues go through the "Server alert" workflow
  if (!["open", "close"].includes(b.action) || !ALERT_KEY.test(String(b.key || ""))) return json({ error: "bad alert" }, 400);
  const ok = await alertWorkflow(env, b.action, b.key, String(b.message || ""), "overseer");
  return ok ? json({ ok: true }) : json({ error: "GitHub refused the alert workflow" }, 502);
}

// The server (tradebot.broker.watch) sends "Authorization: Bearer <IBKR_PUSH_TOKEN>". Same token is a Worker secret.
async function ibkrPush(req, env) {
  if (!env.IBKR_PUSH_TOKEN) return json({ error: "IBKR_PUSH_TOKEN not set" }, 503);
  const m = (req.headers.get("Authorization") || "").match(/^Bearer (.+)$/);
  if (!m || !same(await hmac("push", m[1]), await hmac("push", env.IBKR_PUSH_TOKEN))) return json({ error: "bad token" }, 403);
  const body = await req.text();
  if (body.length > 400000) return json({ error: "too big" }, 413);
  try { JSON.parse(body); } catch { return json({ error: "not JSON" }, 400); }
  await env.DATA.put("ibkr", body);      // free plan: 1,000 writes a day; the watcher sends ~150-300 on a trading day
  return json({ ok: true });
}

async function control(req, env) {
  if (!env.GH_ACTIONS_TOKEN) return json({ error: "GH_ACTIONS_TOKEN not set" }, 500);
  let b = {};
  try { b = await req.json(); } catch { /* empty */ }
  if (!["halt", "resume"].includes(b.action)) return json({ error: "action must be halt or resume" }, 400);
  const reason = String(b.reason || "from the dashboard").slice(0, 200);
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/bot-control.yml/dispatches`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.GH_ACTIONS_TOKEN}`, Accept: "application/vnd.github+json", "Content-Type": "application/json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bot-dashboard-control" },
    body: JSON.stringify({ ref: "main", inputs: { action: b.action, reason } }),
  });
  if (!r.ok) return json({ error: `GitHub said ${r.status}: ${(await r.text()).slice(0, 200)}` }, 502);
  return json({ ok: true, action: b.action });
}

// Paper-trader passes run from 09:00 to 16:00 New York time (James, 5 Dec 2026: start the scanner 30 minutes
// before the open, 2:00 PM UK in winter). The crons in wrangler.toml are in UTC and cover both summer and
// winter, so this keys the window to New York's clock: daylight-saving shifts in either country need no edit,
// including the weeks in March and Oct/Nov when the US and UK change on different dates.
// 09:00-09:29 passes scan and record only (pre-market); the bot never trades before the 09:30 open.
// Market holidays are left to the pass itself, which checks Alpaca's clock and exits.
function inTradingWindow(scheduledTime) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour12: false,
    weekday: "short", hour: "2-digit", minute: "2-digit" }).formatToParts(new Date(scheduledTime)).map((p) => [p.type, p.value]));
  if (["Sat", "Sun"].includes(parts.weekday)) return false;
  const m = (Number(parts.hour) % 24) * 60 + Number(parts.minute);
  return m >= 9 * 60 && m <= 16 * 60;
}

// The time after which a run counts as having done this pass's job.
// Trading passes at :01/:16/:31/:46 are for the 15-minute bar that closed at :00/:15/:30/:45.
// The backup :54 pass only needs no run in the 6 minutes before it (it repeats the :46 one if that ran late).
// The analyst: no run in the 6 minutes before (as before).
function coveredFrom(workflow, scheduledTime) {
  const t = new Date(scheduledTime);
  if (workflow !== "paper-trader.yml") return t.getTime() - 6 * 60 * 1000;
  if (t.getUTCMinutes() === 54) return t.getTime() - 6 * 60 * 1000;
  const q = 15 * 60 * 1000;
  return Math.floor(t.getTime() / q) * q;
}

const QUOTE_CACHE = new Map();     // symbols -> {at, body}: one Alpaca call per 20 seconds per symbol list per isolate

async function quotes(url, env) {
  if (!env.APCA_API_KEY_ID || !env.APCA_API_SECRET_KEY) return json({ error: "live prices are not set up" }, 503);
  const syms = [...new Set(String(url.searchParams.get("symbols") || "").toUpperCase().split(",").map((x) => x.trim()))]
    .filter((x) => /^[A-Z][A-Z0-9.]{0,9}$/.test(x)).slice(0, 25).sort();
  if (!syms.length) return json({ error: "no symbols" }, 400);
  const key = syms.join(","), hit = QUOTE_CACHE.get(key);
  if (hit && Date.now() - hit.at < 20000) return json(hit.body, 200, { "Cache-Control": "no-store" });
  let r;
  try {
    r = await fetch(`https://data.alpaca.markets/v2/stocks/trades/latest?feed=iex&symbols=${encodeURIComponent(key)}`, {
      headers: { "APCA-API-KEY-ID": env.APCA_API_KEY_ID, "APCA-API-SECRET-KEY": env.APCA_API_SECRET_KEY },
    });
  } catch (e) {
    return json({ error: "price feed unreachable" }, 502);
  }
  if (!r.ok) return json({ error: `price feed answered ${r.status}` }, 502);
  const j = await r.json().catch(() => ({}));
  const prices = {};
  for (const [s, t] of Object.entries(j.trades || {})) if (t && typeof t.p === "number") prices[s] = { p: t.p, t: t.t };
  const body = { at: new Date().toISOString(), feed: "iex", prices };
  QUOTE_CACHE.set(key, { at: Date.now(), body });
  if (QUOTE_CACHE.size > 50) QUOTE_CACHE.delete(QUOTE_CACHE.keys().next().value);
  return json(body, 200, { "Cache-Control": "no-store" });
}

const SECURITY = { "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer" };

function json(obj, status = 200, extra = {}) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...SECURITY, ...extra } });
}

function cookie(value, maxAge) {
  return `${COOKIE}=${value}; Path=/; Max-Age=${maxAge}; HttpOnly; Secure; SameSite=Strict`;
}

async function hmac(secret, msg) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function same(a, b) {            // constant-time string compare
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

async function login(req, env) {
  if (!env.DASHBOARD_PASSWORD) return json({ error: "password not set" }, 500);
  let pw = "";
  try { pw = String((await req.json()).password || ""); } catch { /* empty */ }
  // compare digests so the length of the real password is not leaked
  const ok = same(await hmac("pw", pw), await hmac("pw", env.DASHBOARD_PASSWORD));
  if (!ok) {
    await new Promise((r) => setTimeout(r, 1500));   // slows guessing
    return json({ error: "wrong password" }, 403);
  }
  const exp = Math.floor(Date.now() / 1000) + DAYS * 86400;
  const sig = await hmac(env.DASHBOARD_PASSWORD, `session.${exp}`);
  return json({ ok: true }, 200, { "Set-Cookie": cookie(`${exp}.${sig}`, DAYS * 86400) });
}

async function signedIn(req, env) {
  if (!env.DASHBOARD_PASSWORD) return false;
  const m = (req.headers.get("Cookie") || "").match(new RegExp(`(?:^|;\\s*)${COOKIE}=(\\d+)\\.([0-9a-f]{64})`));
  if (!m || Number(m[1]) < Date.now() / 1000) return false;
  return same(m[2], await hmac(env.DASHBOARD_PASSWORD, `session.${m[1]}`));
}
