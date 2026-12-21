# Dynamic OG prototype
Run: `python3 server.py` then open `http://localhost:8000/?name=אשל&title=שלום`
- `/` server-renders og:title/description/image (crawlers don't run JS)
- `/og.png?name=&title=` generates 1200x630 PNG on the fly
- WhatsApp caches previews hard: change `&v=2` or a param to force a fresh preview.
- To test in WhatsApp groups it must be deployed on a public HTTPS URL
  (Vercel/Cloudflare/Render/Railway). Then check with Meta Sharing Debugger:
  https://developers.facebook.com/tools/debug/
