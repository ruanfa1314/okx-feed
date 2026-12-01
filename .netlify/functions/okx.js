export const config = { path: "/api/v5/*" };

export default async (req) => {
  const u = new URL(req.url);
  const path = u.pathname;                       // 已经是 /api/v5/...
  const target = "https://www.okx.com" + path + u.search;
  const h = {};
  for (const [k, v] of req.headers) {
    const lk = k.toLowerCase();
    if (["host", "connection", "content-length", "accept-encoding", "cookie",
         "x-forwarded-for", "x-forwarded-host", "x-real-ip", "cdn-loop",
         "accept-charset", "cf-connecting-ip", "cf-ipcountry", "cf-ray",
         "cf-visitor", "x-nf", "via", "te"].includes(lk)) continue;
    h[k] = v;
  }
  const m = req.method.toUpperCase();
  const body = (m === "GET" || m === "HEAD") ? undefined : await req.text();
  let r;
  try {
    r = await fetch(target, { method: m, headers: h, body, redirect: "manual" });
  } catch (e) {
    return new Response(JSON.stringify({ error: String(e) }),
      { status: 502, headers: { "content-type": "application/json" } });
  }
  const out = new Response(r.body, { status: r.status });
  r.headers.forEach((v, k) => {
    const lk = k.toLowerCase();
    if (["content-encoding", "transfer-encoding", "set-cookie", "connection",
         "content-length"].includes(lk)) return;
    try { out.headers.set(k, v); } catch (e) {}
  });
  return out;
};
