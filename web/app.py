"""MetisCorp Proxy 管理後台（METIS 關卡第 4 題）。

只用 Python 標準函式庫。封鎖清單存在記憶體裡（每位學生各自一個容器），
按下「套用設定」時由伺服器檢查設定，全部正確才顯示答案，答案不會出現在網頁原始碼裡。
"""
import html
import os
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "metis{cHJveHlfcnVsZV9hcHBsaWVk}"
PORT = int(os.environ.get("PORT", "80"))

# 原本就在清單裡、不可刪除的規則（開頭「.」代表包含子網域，與 Squid dstdomain 相同）
ORIGINAL = [".free-games.example", ".torrent-site.example", ".bad-ads.example"]
# 公司與合作夥伴的正常網域：被封到就是誤封
LEGIT = [
    "microsoft.example", "login.microsoft.example", "account.microsoft.example",
    "aadcdn.msftauth.example", "outlook.office.example",
    "metis-corp.example", "intranet.metis-corp.example", "mail.metis-corp.example",
]
# 攻擊者用過的主機（日誌裡出現過的）
ATTACKER = ["login.mlcrosoft.example", "upload.mlcrosoft.example", "mail.mlcrosoft.example"]

STATE = {"rules": list(ORIGINAL), "msg": None, "ok": False, "test": None}


def normalize(raw):
    """把輸入整理成 Squid 的寫法；回傳 (規則, 錯誤訊息)。"""
    text = (raw or "").strip()
    if not text:
        return None, "請輸入網域。"
    if any(unicodedata.east_asian_width(c) in "WF" for c in text):
        return None, "網域裡有全形符號（例如全形的「．」），請切換成英文輸入法再輸入。"
    text = text.lower()
    for prefix in ("https://", "http://"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    text = text.split("/")[0].split("?")[0].strip().rstrip(".")
    sub = text.startswith(".")
    host = text.lstrip(".")
    if host.startswith("*."):
        sub, host = True, host[2:]
    if not host or " " in host or "." not in host:
        return None, f"「{html.escape(raw)}」不是完整的網域，例如 example.com。"
    for ch in host:
        if not (ch.isalnum() or ch in "-."):
            return None, f"「{html.escape(raw)}」含有網域不能用的字元。"
    return ("." if sub else "") + host, None


def blocks(rule, host):
    """Squid dstdomain：.a.com 擋 a.com 與所有子網域；a.com 只擋 a.com 本身。"""
    if rule.startswith("."):
        base = rule[1:]
        return host == base or host.endswith("." + base)
    return host == rule


def blocked_by(host, rules):
    return [r for r in rules if blocks(r, host)]


def check(rules):
    """套用設定前的檢查；回傳 (是否通過, 訊息)。"""
    missing = [r for r in ORIGINAL if r not in rules]
    if missing:
        return False, "原本的封鎖規則被刪掉了：" + "、".join(missing) + "。請按「還原預設」或重新加回去。"
    wrong = [h for h in LEGIT if blocked_by(h, rules)]
    if wrong:
        return False, ("誤封！" + "、".join(wrong) + " 是公司或 Microsoft 的正常網域，"
                       "全公司會無法登入或上網。注意假網域是 mlcrosoft（小寫 L），不是 microsoft。")
    open_hosts = [h for h in ATTACKER if not blocked_by(h, rules)]
    if open_hosts:
        if "mlcrosoft.example" in rules:
            return False, ("只封了 mlcrosoft.example 本身，" + "、".join(open_hosts) + " 還連得到。"
                           "請刪掉這條，重新加入並勾選「包含子網域」。")
        if any(blocked_by(h, rules) for h in ATTACKER):
            return False, ("只封了攻擊者的其中一台主機，" + "、".join(open_hosts) + " 還連得到。"
                           "要封整個 mlcrosoft.example，並勾選「包含子網域」。")
        return False, "攻擊者的網域還沒封鎖。回想第 1～3 關：釣魚連結和收帳密的網域是哪一個？"
    return True, None


PAGE = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MetisCorp Proxy 管理後台</title>
<style>
:root{--bg:#f3f4f6;--card:#fff;--ink:#1f2937;--muted:#6b7280;--line:#e5e7eb;--brand:#1e3a5f;--ok:#047857;--okbg:#ecfdf5;--bad:#b91c1c;--badbg:#fef2f2;--warn:#92400e;--warnbg:#fffbeb}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,"Noto Sans TC","Microsoft JhengHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}
header{background:var(--brand);color:#fff;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
header b{font-size:18px}header span{font-size:13px;opacity:.85}
main{max-width:860px;margin:0 auto;padding:20px;display:grid;gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px}
h2{margin:0 0 10px;font-size:17px}p{margin:6px 0}.muted{color:var(--muted);font-size:14px}
table{width:100%;border-collapse:collapse;font-size:15px}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left}
code{background:#f3f4f6;padding:1px 6px;border-radius:4px}
input[type=text]{width:100%;padding:9px 10px;border:1px solid #cbd5e1;border-radius:6px;font-size:15px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.row input[type=text]{flex:1;min-width:200px}
button{border:0;border-radius:6px;padding:9px 14px;font-size:15px;cursor:pointer;background:var(--brand);color:#fff}
button.ghost{background:#fff;color:var(--ink);border:1px solid #cbd5e1}button.del{background:#fff;color:var(--bad);border:1px solid #fca5a5;padding:5px 10px;font-size:13px}
button.apply{background:var(--ok);font-size:16px;padding:11px 20px}
.msg{border-radius:8px;padding:12px 14px}.bad{background:var(--badbg);color:var(--bad)}.ok{background:var(--okbg);color:var(--ok)}.warn{background:var(--warnbg);color:var(--warn)}
.flag{font-family:ui-monospace,Consolas,monospace;font-size:18px;background:#fff;border:1px dashed var(--ok);padding:8px 12px;display:inline-block;margin:6px 0;word-break:break-all}
ul{margin:6px 0 0 20px;padding:0}li{margin:3px 0}
</style></head><body>
<header><b>MetisCorp Proxy 管理後台</b><span>Squid 6 · 全公司上網都經過這台 · 登入者：SOC 值班人員</span></header>
<main>
<section class="card">
<h2>變更單 #CHG-20261126-07　狀態：待執行</h2>
<p>事由：業務部遭釣魚，帳密被送往假網域。SOC 主管 Cho 已核准<b>先封鎖攻擊者網域</b>（圍堵）。</p>
<p class="muted">規則寫法：<code>.網域</code>＝連子網域一起封鎖（例如 <code>.example.com</code> 會擋 <code>www.example.com</code>）；不加點只擋網域本身。</p>
</section>
{result}
<section class="card">
<h2>目前的封鎖清單（blocked.txt）</h2>
<table><tr><th>規則</th><th>封鎖範圍</th><th></th></tr>{rows}</table>
<form method="post" action="/reset" style="margin-top:10px"><button class="ghost">還原預設</button></form>
</section>
<section class="card">
<h2>新增封鎖</h2>
<form method="post" action="/add">
<div class="row"><input type="text" name="domain" placeholder="輸入要封鎖的網域" autocomplete="off" autocapitalize="off" spellcheck="false">
<label><input type="checkbox" name="sub" checked> 包含子網域</label><button>加入清單</button></div>
</form>
</section>
<section class="card">
<h2>連線測試</h2>
<p class="muted">輸入網址，看套用目前清單後，全公司還連不連得到。</p>
<form method="post" action="/test"><div class="row"><input type="text" name="url" placeholder="例如 login.microsoft.example" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="ghost">測試</button></div></form>
{test}
</section>
<section class="card">
<h2>套用設定</h2>
<p class="muted">按下後系統會先檢查設定（等同 <code>squid -k parse</code>），通過才會重新載入（<code>squid -k reconfigure</code>）並完成變更單。</p>
<form method="post" action="/apply"><button class="apply">套用設定</button></form>
</section>
</main></body></html>"""

DONE = """<section class="card msg ok">
<h2>✅ 設定已套用，變更單完成</h2>
<p>全公司已連不到 <code>mlcrosoft.example</code> 與它底下的所有主機，正常網域不受影響。</p>
<p>變更單編號（第 4 題答案）：</p><div class="flag">{flag}</div>
<p><b>為什麼封在 Proxy，不是防火牆？</b>防火牆多半擋 IP，但釣魚網站的 IP 常換、也可能和正常網站共用，所以網域要在 Proxy 或 DNS 封鎖，全公司一次生效。</p>
<p><b>SOC 調查完成，交接後續處置：</b>SOC 負責查清楚、先圍堵，其餘交給負責的人。</p>
<ul>
<li>IT 服務台 Patty：刪除 student 信箱的轉寄規則、關閉年度簡報.pptx 的匿名分享、重設 student 與 martina.huang 的密碼並登出所有裝置、從全公司信箱刪除這封釣魚信。</li>
<li>SOC 主管 Cho：客戶資料被下載，通報主管與個資窗口評估是否要通知客戶。</li>
</ul>
<p>記住：看寄件人、看連結、不亂輸入密碼。</p>
</section>"""


def scope(rule):
    return f"{rule[1:]} 與所有子網域" if rule.startswith(".") else f"只有 {rule}"


def render():
    rows = "".join(
        f"<tr><td><code>{html.escape(r)}</code></td><td>{html.escape(scope(r))}</td>"
        f"<td><form method='post' action='/delete'><input type='hidden' name='rule' value='{html.escape(r)}'>"
        f"<button class='del'>刪除</button></form></td></tr>"
        for r in STATE["rules"])
    if STATE["ok"]:
        result = DONE.replace("{flag}", FLAG)
    elif STATE["msg"]:
        kind, text = STATE["msg"]
        result = f"<section class='card msg {kind}'>{text}</section>"
    else:
        result = ""
    test = STATE["test"] or ""
    return PAGE.replace("{result}", result).replace("{rows}", rows).replace("{test}", test)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_page(self, body, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self):
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def do_GET(self):
        if urlparse(self.path).path != "/":
            self.send_page("<p>找不到頁面，<a href='/'>回管理後台</a></p>", 404)
            return
        self.send_page(render())

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(min(length, 10000)).decode("utf-8", "replace"))
        get = lambda k: (form.get(k) or [""])[0]
        path = urlparse(self.path).path
        STATE["test"] = None
        if path == "/add":
            rule, err = normalize(get("domain"))
            if err:
                STATE["msg"] = ("bad", err)
            else:
                if get("sub") and not rule.startswith("."):
                    rule = "." + rule
                if rule in STATE["rules"]:
                    STATE["msg"] = ("warn", f"<code>{html.escape(rule)}</code> 已經在清單裡了。")
                else:
                    STATE["rules"].append(rule)
                    STATE["ok"] = False
                    STATE["msg"] = ("warn", f"已加入 <code>{html.escape(rule)}</code>。記得按下方「套用設定」才會生效。")
        elif path == "/delete":
            rule = get("rule")
            if rule in STATE["rules"]:
                STATE["rules"].remove(rule)
                STATE["ok"] = False
                STATE["msg"] = ("warn", f"已刪除 <code>{html.escape(rule)}</code>。")
        elif path == "/reset":
            STATE.update(rules=list(ORIGINAL), ok=False, msg=("warn", "已還原成預設的封鎖清單。"))
        elif path == "/test":
            rule, err = normalize(get("url"))
            if err:
                STATE["test"] = f"<p class='msg bad'>{err}</p>"
            else:
                host = rule.lstrip(".")
                hit = blocked_by(host, STATE["rules"])
                if hit:
                    STATE["test"] = (f"<p class='msg ok'>🚫 <code>{html.escape(host)}</code> 會被封鎖"
                                     f"（符合規則 <code>{html.escape(hit[0])}</code>）。</p>")
                else:
                    STATE["test"] = f"<p class='msg warn'>✅ <code>{html.escape(host)}</code> 可以連線。</p>"
        elif path == "/apply":
            ok, err = check(STATE["rules"])
            STATE["ok"] = ok
            STATE["msg"] = None if ok else ("bad", "❌ 設定沒有套用：" + err)
        self.redirect()


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
