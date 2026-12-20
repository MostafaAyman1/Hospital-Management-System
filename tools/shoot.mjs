// Headless-Chrome screenshot runner (Chrome DevTools Protocol, no npm deps; Node >= 22).
// Usage: node shoot.mjs plan.json
// plan.json = { "base": "http://localhost/hms", "out": "dir", "steps": [ ... ] }
// steps: {"new": true}                      -> fresh browser profile (logged out)
//        {"viewport": [w, h, mobile?]}
//        {"goto": "index.php"}
//        {"eval": "js expression"}          -> runs in page; if it submits a form, add {"waitLoad": true}
//        {"waitLoad": true} | {"wait": ms}
//        {"shot": "file.png", "full": true, "selector": "css"?}
// window.alert/confirm are replaced by a visible yellow banner so the message appears in screenshots.
import { spawn } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const plan = JSON.parse(readFileSync(process.argv[2], "utf8"));
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const PORT = 9333;
mkdirSync(plan.out, { recursive: true });

const BANNER = `(() => {
  const show = (kind, msg) => {
    const add = () => {
      const d = document.createElement('div');
      d.textContent = kind + ': ' + msg;
      d.style.cssText = 'position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:999999;background:#fff3cd;border:2px solid #d39e00;color:#533f03;padding:10px 18px;font:600 15px Arial;border-radius:6px;box-shadow:0 2px 8px rgba(0,0,0,.3);max-width:90%';
      document.body.appendChild(d);
    };
    if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
  };
  window.alert = m => show('alert', m);
  window.confirm = m => { show('confirm (auto-OK)', m); return true; };
})();`;

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function launch() {
  const profile = mkdtempSync(join(tmpdir(), "hmsshot-"));
  const proc = spawn(CHROME, [`--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, "--headless=new",
    "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
  for (let i = 0; i < 50; i++) {
    try { await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); break; } catch { await sleep(200); }
  }
  const tabs = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const page = tabs.find(t => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener("open", r, { once: true }));
  let id = 0;
  const pending = new Map();
  const listeners = [];
  ws.addEventListener("message", ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else listeners.forEach(l => l(m));
  });
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const waitEvent = (name, timeout = 15000) => new Promise(r => {
    const t = setTimeout(() => r(null), timeout);
    const l = m => { if (m.method === name) { clearTimeout(t); listeners.splice(listeners.indexOf(l), 1); r(m); } };
    listeners.push(l);
  });
  await send("Page.enable");
  await send("Page.addScriptToEvaluateOnNewDocument", { source: BANNER });
  return { proc, ws, send, waitEvent };
}

let b = await launch();
let viewport = [1366, 900, false];
const setViewport = async () => b.send("Emulation.setDeviceMetricsOverride",
  { width: viewport[0], height: viewport[1], deviceScaleFactor: 1, mobile: !!viewport[2] });
await setViewport();

for (const s of plan.steps) {
  if (s.new) { b.ws.close(); b.proc.kill(); await sleep(500); b = await launch(); await setViewport(); }
  if (s.viewport) { viewport = s.viewport; await setViewport(); }
  if (s.goto) {
    const ev = b.waitEvent("Page.loadEventFired");
    await b.send("Page.navigate", { url: s.goto.startsWith("http") ? s.goto : `${plan.base}/${s.goto}` });
    await ev; await sleep(700);
  }
  if (s.eval) {
    const ev = s.waitLoad ? b.waitEvent("Page.loadEventFired") : null;
    const r = await b.send("Runtime.evaluate", { expression: s.eval, awaitPromise: true });
    if (r.result?.exceptionDetails) console.error("eval error:", s.eval, r.result.exceptionDetails.text);
    if (ev) { await ev; await sleep(800); }
  } else if (s.waitLoad) { await b.waitEvent("Page.loadEventFired"); await sleep(800); }
  if (s.wait) await sleep(s.wait);
  if (s.shot) {
    let clip;
    if (s.selector) {
      const r = await b.send("Runtime.evaluate", { expression:
        `(() => { const e = document.querySelector(${JSON.stringify(s.selector)}); if (!e) return null; e.scrollIntoView(); const r = e.getBoundingClientRect(); return JSON.stringify({x: r.x + scrollX, y: r.y + scrollY, width: r.width, height: r.height}); })()`,
        returnByValue: true });
      if (r.result?.result?.value) clip = { ...JSON.parse(r.result.result.value), scale: 1 };
    }
    const shot = await b.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: !!s.full, ...(clip ? { clip } : {}) });
    if (!shot.result) { console.error("screenshot failed", s.shot, shot.error); continue; }
    writeFileSync(join(plan.out, s.shot), Buffer.from(shot.result.data, "base64"));
    console.log("saved", s.shot);
  }
}
b.ws.close();
b.proc.kill();
