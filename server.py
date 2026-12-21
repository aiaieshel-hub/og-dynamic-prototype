#!/usr/bin/env python3
"""Dynamic OpenGraph prototype.
GET /?name=אשל&title=שלום&v=1  -> HTML with og tags pointing to /og.png?name=...
GET /og.png?name=אשל&title=שלום -> 1200x630 PNG generated on the fly.
WhatsApp/Facebook crawlers do not run JS, so og tags must be server-rendered.
"""
import html, io, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, quote
from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSansHebrew-Regular.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def render_png(name, title):
    img = Image.new("RGB", (1200, 630), (18, 24, 38))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 560, 1200, 630], fill=(220, 38, 38))  # Hapoel red stripe
    f_title = ImageFont.truetype(FONT_BOLD, 84)
    f_name = ImageFont.truetype(FONT_BOLD, 120)
    f_sub = ImageFont.truetype(FONT_REG, 44)
    # PIL + libraqm shapes Hebrew RTL correctly when available
    d.text((600, 150), title, font=f_title, fill=(255, 255, 255), anchor="mm", direction="rtl", language="he")
    d.text((600, 320), name, font=f_name, fill=(250, 204, 21), anchor="mm", direction="rtl", language="he")
    d.text((600, 460), "תמונת שיתוף דינמית נוצרה בשרת לפי הכתובת", font=f_sub, fill=(203, 213, 225), anchor="mm", direction="rtl", language="he")
    buf = io.BytesIO(); img.save(buf, "PNG"); return buf.getvalue()

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        name = q.get("name", ["אשל"])[0][:40]
        title = q.get("title", ["שלום"])[0][:60]
        base = f"http://{self.headers.get('Host','localhost:8000')}"
        if u.path == "/og.png":
            body = render_png(name, title)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers(); self.wfile.write(body); return
        og_img = f"{base}/og.png?name={quote(name)}&title={quote(title)}"
        page = f"""<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<title>{html.escape(title)} {html.escape(name)}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)} {html.escape(name)}">
<meta property="og:description" content="אבטיפוס OG דינמי: שנו name/title בכתובת, שלחו בוואטסאפ, ראו תמונה אחרת.">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
</head><body style="font-family:sans-serif;text-align:center">
<h1>{html.escape(title)} {html.escape(name)}</h1>
<img src="/og.png?name={quote(name)}&title={quote(title)}" style="max-width:90%">
<p>נסו: <code>?name=נועה&amp;title=מזל+טוב</code> — והוסיפו <code>&amp;v=2</code> כדי לעקוף cache של וואטסאפ.</p>
</body></html>"""
        body = page.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"http://localhost:{port}/?name=אשל&title=שלום")
    HTTPServer(("0.0.0.0", port), H).serve_forever()
