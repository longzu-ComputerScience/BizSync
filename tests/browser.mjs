// Điều khiển Edge hoặc Chrome qua DevTools Protocol, không cần cài thêm thư viện.
import { spawn } from 'node:child_process'
import { mkdtempSync, rmSync, writeFileSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const BIN = [process.env.BROWSER, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(p => p && existsSync(p))
export const wait = ms => new Promise(r => setTimeout(r, ms))

export async function open(url, width = 1440, height = 900) {
  const dir = mkdtempSync(join(tmpdir(), 'bizsync-')), port = 9300 + Math.floor(Math.random() * 600)
  const proc = spawn(BIN, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, '--no-first-run', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' })
  let page
  for (let i = 0; i < 60 && !page; i++) { await wait(200); page = await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json()).then(l => l.find(t => t.type === 'page')).catch(() => null) }
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
  let id = 0; const wait4 = new Map(), errors = [], dialogs = []
  ws.onmessage = m => {
    const d = JSON.parse(m.data)
    if (d.id) { const [ok, no] = wait4.get(d.id); wait4.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result) }
    else if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text)
    else if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errors.push(d.params.entry.text + ' ' + (d.params.entry.url || ''))
    else if (d.method === 'Page.javascriptDialogOpening') { dialogs.push(d.params.message); send('Page.handleJavaScriptDialog', { accept: true, promptText: d.params.defaultPrompt }) }
  }
  const send = (method, params = {}) => new Promise((ok, no) => { wait4.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })) })
  for (const x of ['Page', 'Runtime', 'Log']) await send(x + '.enable')
  const size = (w, hh, mobile = false) => send('Emulation.setDeviceMetricsOverride', { width: w, height: hh, deviceScaleFactor: mobile ? 2 : 1.5, mobile })
  await size(width, height); await send('Page.navigate', { url }); await wait(1200)
  const js = async s => { const r = await send('Runtime.evaluate', { expression: `(async()=>{${s}})()`, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description); return r.result.value }
  const until = async (s, ms = 8000) => { for (let t = 0; t < ms; t += 100) { if (await js(`return !!(${s})`)) return; await wait(100) } throw Error('Hết giờ chờ: ' + s) }
  const shot = async (file, full = false) => {
    const p = { format: 'png' }
    if (full) { const m = await send('Page.getLayoutMetrics'); p.captureBeyondViewport = true; p.clip = { x: 0, y: 0, width: m.cssContentSize.width, height: m.cssContentSize.height, scale: 1 } }
    writeFileSync(file, Buffer.from((await send('Page.captureScreenshot', p)).data, 'base64'))
  }
  const key = async (k, code = k) => { for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: { Escape: 27, Tab: 9, Enter: 13, ' ': 32 }[k], text: type === 'keyDown' && k === ' ' ? ' ' : undefined }) }
  const close = async () => { await send('Browser.close').catch(() => {}); await wait(400); try { rmSync(dir, { recursive: true, force: true }) } catch { /* Edge nhả file chậm */ } }
  return { js, until, shot, key, size, close, send, errors, dialogs, click: s => js(`const e=document.querySelector(${JSON.stringify(s)});if(!e)throw Error('Không thấy ${s.replace(/['"\\]/g, '')}');e.click()`) }
}
