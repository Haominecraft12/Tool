import json
import random
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SAMPLE_JOBS = [
    {"id": "JOB_201", "platform": "TikTok", "target": "@tech_review_vn", "reward": 35},
    {"id": "JOB_202", "platform": "TikTok", "target": "@python_automation", "reward": 40},
    {"id": "JOB_203", "platform": "Instagram", "target": "@design_daily", "reward": 50},
    {"id": "JOB_204", "platform": "TikTok", "target": "@ai_news_2026", "reward": 45},
    {"id": "JOB_205", "platform": "Instagram", "target": "@mobile_dev_tips", "reward": 55},
]

STATE = {
    "running": False,
    "completed": 0,
    "reward": 0,
    "device": "127.0.0.1:5555",
    "min_delay": 2.0,
    "max_delay": 4.0,
    "logs": ["[Hệ thống] Sẵn sàng. Nhấn 'Bắt đầu chạy' để trình diễn."],
}
STATE_LOCK = threading.Lock()


def add_log(msg):
    timestamp = time.strftime("%H:%M:%S")
    with STATE_LOCK:
        STATE["logs"].append(f"[{timestamp}] {msg}")
        if len(STATE["logs"]) > 80:
            STATE["logs"] = STATE["logs"][-80:]


def bot_worker():
    while True:
        with STATE_LOCK:
            if not STATE["running"]:
                break
            device = STATE["device"]
            d_min = STATE["min_delay"]
            d_max = STATE["max_delay"]

        job = random.choice(SAMPLE_JOBS)
        add_log(f"[1/4] API GET -> Nhận {job['id']} ({job['platform']}): {job['target']} (+{job['reward']}đ)")
        time.sleep(random.uniform(0.8, 1.3))

        with STATE_LOCK:
            if not STATE["running"]:
                break

        add_log(f"[2/4] ADB ({device}) -> Mở liên kết tới {job['target']}...")
        time.sleep(random.uniform(0.9, 1.5))

        with STATE_LOCK:
            if not STATE["running"]:
                break

        tap_x = random.randint(520, 560)
        tap_y = random.randint(800, 840)
        add_log(f"[3/4] ADB TAP -> Thực thi: input tap {tap_x} {tap_y} (Nhấn Follow)")
        time.sleep(random.uniform(0.8, 1.4))

        with STATE_LOCK:
            if not STATE["running"]:
                break

        with STATE_LOCK:
            STATE["completed"] += 1
            STATE["reward"] += job["reward"]
        add_log(f"[4/4] API POST -> Hoàn thành {job['id']}! Đã cộng {job['reward']}đ.")

        pause = round(random.uniform(d_min, d_max), 1)
        add_log(f"      Tạm nghỉ {pause}s mô phỏng hành vi người dùng...\n")

        steps = int(pause * 5)
        for _ in range(max(1, steps)):
            with STATE_LOCK:
                if not STATE["running"]:
                    break
            time.sleep(0.2)


HTML_PAGE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Demo Tool Tự Động Hóa (PC & Android)</title>
<style>
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; background: #0f172a; color: #f1f5f9; padding: 16px; }
  .container { max-width: 780px; margin: 0 auto; }
  .header { background: #1e293b; padding: 16px; border-radius: 12px; border: 1px solid #334155; margin-bottom: 14px; }
  .header h1 { margin: 0 0 4px 0; font-size: 18px; color: #38bdf8; }
  .header p { margin: 0; font-size: 13px; color: #94a3b8; }
  .card { background: #1e293b; padding: 14px; border-radius: 12px; border: 1px solid #334155; margin-bottom: 14px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
  label { display: block; font-size: 12px; color: #94a3b8; margin-bottom: 4px; }
  input { width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 14px; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; }
  .btn-group { display: flex; gap: 8px; }
  button { padding: 10px 16px; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 14px; }
  .btn-start { background: #10b981; color: #052e16; }
  .btn-start:disabled { background: #334155; color: #64748b; cursor: not-allowed; }
  .btn-stop { background: #ef4444; color: #fff; }
  .btn-stop:disabled { background: #334155; color: #64748b; cursor: not-allowed; }
  .btn-clear { background: #475569; color: #f8fafc; }
  .stats { font-size: 14px; font-weight: 600; color: #34d399; }
  .log-box { background: #020617; border: 1px solid #334155; border-radius: 10px; padding: 12px; height: 340px; overflow-y: auto; font-family: monospace; font-size: 13px; line-height: 1.5; white-space: pre-wrap; color: #cbd5e1; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>MÔ PHỎNG CÔNG CỤ TỰ ĐỘNG HÓA FOLLOW (RPA DEMO)</h1>
    <p>Phiên bản đa nền tảng (PC & Android) | Kiến trúc HTTP API + ADB Bridge</p>
  </div>

  <div class="card">
    <div class="grid">
      <div>
        <label>Thiết bị ADB / Local</label>
        <input id="device" value="127.0.0.1:5555">
      </div>
      <div>
        <label>Delay tối thiểu (giây)</label>
        <input id="minDelay" type="number" value="2" min="1" step="0.5">
      </div>
      <div>
        <label>Delay tối đa (giây)</label>
        <input id="maxDelay" type="number" value="4" min="1" step="0.5">
      </div>
    </div>
  </div>

  <div class="card controls">
    <div class="btn-group">
      <button id="btnStart" class="btn-start" onclick="startTool()">▶ Bắt đầu chạy</button>
      <button id="btnStop" class="btn-stop" onclick="stopTool()" disabled>⏹ Dừng lại</button>
      <button class="btn-clear" onclick="clearLogs()">🗑 Xóa log</button>
    </div>
    <div class="stats" id="stats">Hoàn thành: 0 job | Tích lũy: 0đ</div>
  </div>

  <div class="log-box" id="logBox"></div>
</div>

<script>
  let lastLogCount = 0;

  async function startTool() {
    const payload = {
      device: document.getElementById('device').value,
      min_delay: parseFloat(document.getElementById('minDelay').value) || 2,
      max_delay: parseFloat(document.getElementById('maxDelay').value) || 4
    };
    await fetch('/api/start', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    refreshState();
  }

  async function stopTool() {
    await fetch('/api/stop', { method: 'POST' });
    refreshState();
  }

  async function clearLogs() {
    await fetch('/api/clear', { method: 'POST' });
    lastLogCount = 0;
    refreshState();
  }

  async function refreshState() {
    try {
      const res = await fetch('/api/state');
      const data = await res.json();
      document.getElementById('btnStart').disabled = data.running;
      document.getElementById('btnStop').disabled = !data.running;
      document.getElementById('stats').textContent = `Hoàn thành: ${data.completed} job | Tích lũy: ${data.reward}đ`;

      const logBox = document.getElementById('logBox');
      const shouldScroll = logBox.scrollTop + logBox.clientHeight >= logBox.scrollHeight - 20;
      logBox.textContent = data.logs.join('\n');
      if (shouldScroll || data.logs.length !== lastLogCount) {
        logBox.scrollTop = logBox.scrollHeight;
        lastLogCount = data.logs.length;
      }
    } catch (e) {}
  }

  setInterval(refreshState, 600);
  refreshState();
</script>
</body>
</html>
"""


class DemoRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            content = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == "/api/state":
            with STATE_LOCK:
                snapshot = dict(STATE)
                snapshot["logs"] = list(STATE["logs"])
            self._send_json(snapshot)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        data = json.loads(raw or "{}")

        if self.path == "/api/start":
            start_worker = False
            with STATE_LOCK:
                if not STATE["running"]:
                    STATE["running"] = True
                    STATE["device"] = str(data.get("device", "127.0.0.1:5555")).strip() or "127.0.0.1:5555"
                    d_min = max(1.0, float(data.get("min_delay", 2.0)))
                    d_max = max(d_min, float(data.get("max_delay", 4.0)))
                    STATE["min_delay"] = d_min
                    STATE["max_delay"] = d_max
                    start_worker = True
            if start_worker:
                add_log(">>> Khởi động luồng tự động hóa...")
                threading.Thread(target=bot_worker, daemon=True).start()
            self._send_json({"ok": True})

        elif self.path == "/api/stop":
            with STATE_LOCK:
                STATE["running"] = False
            add_log("<<< Đã dừng công cụ theo yêu cầu.")
            self._send_json({"ok": True})

        elif self.path == "/api/clear":
            with STATE_LOCK:
                STATE["logs"] = ["[Hệ thống] Đã xóa nhật ký."]
            self._send_json({"ok": True})


if __name__ == "__main__":
    PORT = 8080
    server = ThreadingHTTPServer(("0.0.0.0", PORT), DemoRequestHandler)
    url = f"http://127.0.0.1:{PORT}"
    print("=" * 52)
    print(f"Tool đã sẵn sàng! Mở trình duyệt truy cập: {url}")
    print("Nhấn Ctrl + C để tắt chương trình.")
    print("=" * 52)
    try:
        webbrowser.open(url)
    except Exception:
        pass
    server.serve_forever()
