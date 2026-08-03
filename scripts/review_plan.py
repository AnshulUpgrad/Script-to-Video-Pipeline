"""Browser review for generated scene cards.

Reads planning/segments.json, serves a non-technical planning view, and saves
approvals/comments to planning/plan_review.json. Standard library only.

Usage:
    python scripts/review_plan.py
    python scripts/review_plan.py --no-open --port 8765
"""

from __future__ import annotations

import argparse
import hashlib
import json
import threading
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "planning" / "segment_spec.json"
SEGMENTS_PATH = ROOT / "planning" / "segments.json"
REVIEW_PATH = ROOT / "planning" / "plan_review.json"
STATUSES = {"pending", "approved", "changes"}


def plan_digest() -> str:
    if not PLAN_PATH.exists() or not SEGMENTS_PATH.exists():
        return ""
    digest = hashlib.sha256()
    digest.update(PLAN_PATH.read_bytes())
    digest.update(SEGMENTS_PATH.read_bytes())
    return digest.hexdigest()


def load_segments() -> list[dict[str, Any]]:
    if not SEGMENTS_PATH.exists():
        raise FileNotFoundError(
            "planning/segments.json is missing; run scripts/segment.py first"
        )
    return json.loads(SEGMENTS_PATH.read_text(encoding="utf-8"))["segments"]


def load_review() -> dict[str, Any]:
    digest = plan_digest()
    if REVIEW_PATH.exists():
        try:
            data = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
            if data.get("plan_digest") == digest:
                return data
        except json.JSONDecodeError:
            pass
    return {"plan_digest": digest, "updated_at": None, "scenes": {}}


def save_review(scene_id: str, status: str, comment: str) -> dict[str, Any]:
    scene_ids = {scene["id"] for scene in load_segments()}
    if scene_id not in scene_ids:
        raise ValueError(f"unknown scene: {scene_id}")
    if status not in STATUSES:
        raise ValueError(f"invalid status: {status}")

    data = load_review()
    data["scenes"][scene_id] = {
        "status": status,
        "comment": comment.strip()[:2000],
    }
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    REVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = REVIEW_PATH.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(REVIEW_PATH)
    return data


def approval_error() -> str | None:
    """Return the plain-language reason scene building must stop, if any."""
    try:
        scenes = load_segments()
    except (FileNotFoundError, KeyError, json.JSONDecodeError) as exc:
        return str(exc)

    if not REVIEW_PATH.exists():
        return "planning review has not been completed"
    try:
        data = json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return "planning/plan_review.json is invalid"
    if data.get("plan_digest") != plan_digest():
        return "the plan changed after it was reviewed"

    not_approved = [
        scene["id"]
        for scene in scenes
        if data.get("scenes", {}).get(scene["id"], {}).get("status") != "approved"
    ]
    if not_approved:
        return "cards still need approval: " + ", ".join(not_approved)
    return None


HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Video plan review</title>
  <style>
    :root { color-scheme: dark; --bg:#0b0d12; --panel:#151923; --line:#303746;
      --text:#f4f6fa; --muted:#a5adbd; --accent:#64d8cb; --accent2:#c6a7ff;
      --ok:#5ddb95; --warn:#ffcc66; --danger:#ff7185; }
    * { box-sizing:border-box; }
    body { margin:0; background:var(--bg); color:var(--text); font:16px/1.5 Inter,Segoe UI,sans-serif; }
    header { position:sticky; top:0; z-index:3; padding:20px max(24px,calc((100vw - 1180px)/2));
      background:#0b0d12ee; border-bottom:1px solid var(--line); backdrop-filter:blur(12px); }
    header h1 { margin:0; font-size:24px; } header p { margin:4px 0 0; color:var(--muted); }
    .progress { margin-top:12px; height:7px; background:#252b37; border-radius:99px; overflow:hidden; }
    .progress span { display:block; height:100%; background:var(--ok); transition:width .2s; }
    main { max-width:1180px; margin:0 auto; padding:28px 24px 80px; display:grid; gap:24px; }
    .card { background:var(--panel); border:1px solid var(--line); border-radius:18px; overflow:hidden; }
    .card.approved { border-color:#3b7b5d; } .card.changes { border-color:#8d4450; }
    .card-head { display:flex; justify-content:space-between; gap:16px; padding:20px 22px; border-bottom:1px solid var(--line); }
    .eyebrow { color:var(--accent); font-size:12px; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
    h2 { margin:3px 0 0; font-size:25px; } .meta { color:var(--muted); text-align:right; white-space:nowrap; }
    .inside { display:grid; grid-template-columns:minmax(0,1.5fr) minmax(300px,1fr); gap:22px; padding:22px; }
    .screen { min-height:360px; aspect-ratio:16/9; background:#0e1118; border:1px solid #3a4354;
      border-radius:12px; overflow:hidden; display:flex; padding:24px; box-shadow:inset 0 0 50px #0008; }
    .copy { flex:1; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:22px; }
    .mixed .copy { flex:0 0 40%; align-items:flex-start; text-align:left; padding:18px; border-right:1px solid var(--line); }
    .preview-kicker { color:var(--accent); font-size:11px; font-weight:800; letter-spacing:.12em; }
    .preview-heading { font-size:clamp(24px,3vw,42px); line-height:1.08; font-weight:750; margin:9px 0; }
    .preview-body { color:var(--muted); max-width:580px; }
    .items { width:100%; display:grid; gap:8px; margin-top:18px; }
    .item { padding:10px 12px; border:1px solid var(--line); border-radius:8px; background:#191e29; }
    .manim { flex:1; display:flex; align-items:center; justify-content:center; text-align:center; padding:24px;
      color:#d9dded; background:radial-gradient(circle at 50% 45%,#252239,#10131a 65%); }
    .manim strong { display:block; color:var(--accent2); letter-spacing:.1em; font-size:12px; margin-bottom:10px; }
    .detail h3 { margin:0 0 5px; font-size:13px; color:var(--muted); text-transform:uppercase; letter-spacing:.08em; }
    .detail p { margin:0 0 18px; } .transcript { padding-left:14px; border-left:3px solid var(--accent); }
    details { border-top:1px solid var(--line); padding-top:12px; } summary { cursor:pointer; color:var(--accent); }
    ol { padding-left:21px; color:var(--muted); } li { margin:5px 0; }
    textarea { width:100%; min-height:80px; margin-top:16px; resize:vertical; border:1px solid var(--line);
      border-radius:9px; padding:11px; background:#0e1118; color:var(--text); font:inherit; }
    .actions { display:flex; gap:9px; margin-top:10px; flex-wrap:wrap; }
    button { border:1px solid var(--line); border-radius:8px; padding:9px 13px; color:var(--text); background:#252b37;
      font-weight:700; cursor:pointer; } button:hover { filter:brightness(1.16); }
    .approve { background:#214e3a; border-color:#397d5b; } .change { background:#552a32; border-color:#914653; }
    .pending { color:var(--warn); } .saved { color:var(--ok); font-size:13px; align-self:center; }
    @media (max-width:820px) { .inside { grid-template-columns:1fr; } .screen { min-height:260px; }
      .card-head { flex-direction:column; } .meta { text-align:left; } }
  </style>
</head>
<body>
  <header><h1>Video plan review</h1><p id="summary">Loading scene cards…</p><div class="progress"><span id="bar"></span></div></header>
  <main id="cards"></main>
  <script id="payload" type="application/json">__PAYLOAD__</script>
  <script>
    const data = JSON.parse(document.getElementById('payload').textContent);
    const reviews = data.review.scenes || {};
    const el = (tag, cls, text) => { const n=document.createElement(tag); if(cls)n.className=cls; if(text!==undefined)n.textContent=text; return n; };

    function preview(scene) {
      const card=scene.card || {}; const p=card.preview || {}; const screen=el('div','screen '+(scene.engine==='mixed'?'mixed':''));
      const copy=el('div','copy');
      copy.append(el('div','preview-kicker',p.kicker || 'SCENE PREVIEW'));
      copy.append(el('div','preview-heading',p.heading || card.title || scene.core_idea));
      if(p.body) copy.append(el('div','preview-body',p.body));
      if((p.items||[]).length){ const items=el('div','items'); p.items.forEach(x=>items.append(el('div','item',x))); copy.append(items); }
      const manim=el('div','manim'); const box=el('div'); box.append(el('strong','', 'MANIM VISUAL')); box.append(el('div','',p.manim_description || scene.core_idea)); manim.append(box);
      if(scene.engine==='manim') screen.append(manim); else { screen.append(copy); if(scene.engine==='mixed') screen.append(manim); }
      return screen;
    }

    function updateSummary(){ const count=data.scenes.filter(s=>(reviews[s.id]||{}).status==='approved').length;
      document.getElementById('summary').textContent=`${count} of ${data.scenes.length} scenes approved`;
      document.getElementById('bar').style.width=`${100*count/data.scenes.length}%`; }

    async function save(scene, card, status, comment, note){
      note.textContent='Saving…';
      const response=await fetch('/api/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scene_id:scene.id,status,comment})});
      if(!response.ok){ note.textContent='Save failed'; return; }
      reviews[scene.id]={status,comment}; card.classList.remove('approved','changes'); card.classList.add(status);
      note.textContent='Saved'; updateSummary();
    }

    data.scenes.forEach(scene=>{
      const review=reviews[scene.id]||{status:'pending',comment:''}; const card=el('article','card '+review.status);
      const head=el('div','card-head'); const name=el('div'); name.append(el('div','eyebrow',`${scene.id} · ${scene.engine}`));
      name.append(el('h2','',(scene.card||{}).title || scene.core_idea)); head.append(name);
      head.append(el('div','meta',`${scene.duration.toFixed(1)} seconds · ${scene.duration_in_frames} frames`)); card.append(head);
      const inside=el('div','inside'); inside.append(preview(scene)); const detail=el('div','detail');
      detail.append(el('h3','','Purpose')); detail.append(el('p','',(scene.card||{}).purpose || scene.core_idea));
      detail.append(el('h3','','Narration')); detail.append(el('p','transcript',scene.transcript));
      const more=el('details'); const summary=el('summary','','Visual progression and sync'); more.append(summary);
      const list=el('ol'); (scene.visual_sequence||[]).forEach(x=>list.append(el('li','',x))); more.append(list);
      if((scene.sync_moments||[]).length){ more.append(el('h3','','Narration sync')); const sync=el('ul'); scene.sync_moments.forEach(x=>sync.append(el('li','',x))); more.append(sync); }
      detail.append(more); const comment=el('textarea'); comment.placeholder='Comment or requested change'; comment.value=review.comment||''; detail.append(comment);
      const actions=el('div','actions'); const approve=el('button','approve','Approve'); const change=el('button','change','Request changes'); const reset=el('button','','Reset'); const note=el('span','saved','');
      approve.onclick=()=>save(scene,card,'approved',comment.value,note); change.onclick=()=>save(scene,card,'changes',comment.value,note); reset.onclick=()=>save(scene,card,'pending',comment.value,note);
      actions.append(approve,change,reset,note); detail.append(actions); inside.append(detail); card.append(inside); document.getElementById('cards').append(card);
    });
    updateSummary();
  </script>
</body>
</html>"""


class ReviewHandler(BaseHTTPRequestHandler):
    def send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        if self.path == "/api/review":
            self.send_json(load_review())
            return
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        try:
            payload = {"scenes": load_segments(), "review": load_review()}
        except (FileNotFoundError, KeyError, json.JSONDecodeError) as exc:
            self.send_error(500, str(exc))
            return
        encoded = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
        body = HTML.replace("__PAYLOAD__", encoded).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        if self.path != "/api/review":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 1_000_000:
                raise ValueError("request too large")
            request = json.loads(self.rfile.read(size))
            data = save_review(
                str(request.get("scene_id", "")),
                str(request.get("status", "")),
                str(request.get("comment", "")),
            )
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            self.send_json({"error": str(exc)}, 400)
            return
        self.send_json(data)

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"  {self.address_string()}  {fmt % args}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()

    try:
        scenes = load_segments()
    except (FileNotFoundError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(exc)

    server = ThreadingHTTPServer((args.host, args.port), ReviewHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"reviewing {len(scenes)} scene cards at {url}")
    print("press Ctrl+C to stop")
    if not args.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nreview server stopped")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
