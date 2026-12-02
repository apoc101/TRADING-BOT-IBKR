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
    if (url.pathname.startsWith("/api/")) return json({ error: "not found" }, 404);
    return env.ASSETS.fetch(req);
  },
};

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
