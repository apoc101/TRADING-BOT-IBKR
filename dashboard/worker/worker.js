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
    const analyst = t.getUTCMinutes() === 20 && [20, 21].includes(t.getUTCHours());   // the "20 20,21" cron in wrangler.toml
    if (!analyst && !inTradingWindow(event.scheduledTime)) {
      console.log(`skip paper-trader.yml (${event.cron}): outside 09:00-16:00 New York`);
      return;
    }
    ctx.waitUntil(runWorkflow(env, event.cron, analyst ? "post-day-analysis.yml" : "paper-trader.yml", event.scheduledTime));
  },
};

const REPO = "apoc101/TRADING-BOT-IBKR";

async function runWorkflow(env, cron, workflow, scheduledTime = Date.now()) {
  if (!env.GH_ACTIONS_TOKEN) { console.log(`GH_ACTIONS_TOKEN not set; ${workflow} not started`); return; }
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
