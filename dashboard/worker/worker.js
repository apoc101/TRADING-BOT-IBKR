// Bot dashboard Worker (Cloudflare Workers free plan).
// Static files in ../app are served by Cloudflare directly; they hold no data.
// This script answers /api/*: a password login that sets a signed cookie, and the data,
// which the GitHub workflow writes into the KV namespace after every bot pass.
// No Alpaca or GitHub key ever reaches this Worker or the browser.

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
    // The kill switch (docs/overseer.md): starts the "Bot control" workflow, which writes the halt file every bot reads.
    if (url.pathname === "/api/control" && req.method === "POST") {
      if (!(await signedIn(req, env))) return json({ error: "sign in" }, 401);
      return control(req, env);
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
    ctx.waitUntil(runWorkflow(env, event.cron, analyst ? "post-day-analysis.yml" : "paper-trader.yml"));
  },
};

const REPO = "apoc101/TRADING-BOT-IBKR";

async function runWorkflow(env, cron, workflow) {
  if (!env.GH_ACTIONS_TOKEN) { console.log(`GH_ACTIONS_TOKEN not set; ${workflow} not started`); return; }
  const gh = (path, init = {}) => fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${workflow}${path}`, {
    ...init,
    headers: { Authorization: `Bearer ${env.GH_ACTIONS_TOKEN}`, Accept: "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bot-dashboard-cron", ...(init.headers || {}) },
  });
  // Skip if a pass is already queued or running, or one started in the last 6 minutes (e.g. GitHub's own cron).
  // 6, not 8: the backup ":54" pass comes 8 minutes after the ":46" one and must not be skipped.
  const r = await gh("/runs?per_page=1");
  if (r.ok) {
    const last = (await r.json()).workflow_runs?.[0];
    if (last && (["queued", "in_progress", "waiting", "pending"].includes(last.status) ||
                 Date.now() - Date.parse(last.created_at) < 6 * 60 * 1000)) {
      console.log(`skip ${workflow} (${cron}): run ${last.id} ${last.status}, started ${last.created_at}`);
      return;
    }
  }
  const d = await gh("/dispatches", { method: "POST", body: JSON.stringify({ ref: "main" }), headers: { "Content-Type": "application/json" } });
  console.log(`dispatch ${workflow} (${cron}): HTTP ${d.status}${d.ok ? "" : " " + (await d.text()).slice(0, 200)}`);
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
