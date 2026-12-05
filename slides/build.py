"""Build slides/index.html from src/deck.json, src/deck.css and src/slides/*.html.

    python3 slides/build.py

Open index.html in a browser. Arrow keys or click to move, N for speaker
notes, F for full screen. #7 in the URL opens slide 7.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "src"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{fonts}
<style>
html, body {{ margin: 0; height: 100%; background: #2A1020; overflow: hidden; }}
#deck {{ position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0; }}
#deck > section {{ position: absolute; inset: 0; box-sizing: border-box; overflow: hidden; display: none; }}
#deck > section.on {{ display: block; }}
#deck > section > aside {{ display: none; }}
#deck .t1, #deck .t2 {{ white-space: nowrap; }}
#notes {{ position: fixed; left: 0; right: 0; bottom: 0; max-height: 30vh; overflow: auto; margin: 0;
  padding: 12px 20px; background: rgba(42,16,32,.94); color: #FBF1F5; font: 15px/1.5 Inter, system-ui, sans-serif; display: none; }}
body.notes #notes {{ display: block; }}
#count {{ position: fixed; right: 14px; bottom: 10px; font: 13px Inter, system-ui, sans-serif; color: #F2D3E0; opacity: .7; }}
body.notes #count {{ display: none; }}
@media print {{
  html, body {{ overflow: visible; background: none; }}
  #deck {{ position: static; transform: none !important; width: auto; height: auto; }}
  #deck > section {{ position: relative; display: block; width: 1920px; height: 1080px; page-break-after: always; }}
  #notes, #count {{ display: none !important; }}
}}
@page {{ size: 1920px 1080px; margin: 0; }}
</style>
<style>
{css}
</style>
</head>
<body>
<div id="deck">
{slides}
</div>
<p id="notes"></p>
<div id="count"></div>
<script>
const deck = document.getElementById("deck");
const slides = [...deck.children];
const notes = document.getElementById("notes");
const count = document.getElementById("count");
let i = 0;
function fit() {{
  const s = Math.min(innerWidth / 1920, innerHeight / 1080);
  deck.style.transform = `scale(${{s}}) translate(-50%, -50%)`;
}}
function show(n) {{
  i = Math.max(0, Math.min(slides.length - 1, n));
  slides.forEach((el, k) => el.classList.toggle("on", k === i));
  const a = slides[i].querySelector(":scope > aside");
  notes.textContent = a ? a.textContent.trim() : "";
  count.textContent = `${{i + 1}} / ${{slides.length}}`;
  history.replaceState(null, "", "#" + (i + 1));
}}
addEventListener("resize", fit);
addEventListener("hashchange", () => show((parseInt(location.hash.slice(1), 10) || 1) - 1));
addEventListener("keydown", e => {{
  if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(e.key)) show(i + 1);
  else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(e.key)) show(i - 1);
  else if (e.key === "Home") show(0);
  else if (e.key === "End") show(slides.length - 1);
  else if (e.key === "n" || e.key === "N") document.body.classList.toggle("notes");
  else if (e.key === "f" || e.key === "F") document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
  else return;
  e.preventDefault();
}});
deck.addEventListener("click", e => show(i + (e.clientX < innerWidth / 3 ? -1 : 1)));
fit();
show((parseInt(location.hash.slice(1), 10) || 1) - 1);
</script>
</body>
</html>
"""


def main():
    deck = json.loads((SRC / "deck.json").read_text(encoding="utf-8"))
    css = (SRC / "deck.css").read_text(encoding="utf-8")
    fonts = "\n".join(
        f'<link href="{f["href"]}" rel="stylesheet">'
        for f in deck.get("faces", {}).values() if "href" in f
    )
    slides = "\n".join(
        (SRC / "slides" / f"{sid}.html").read_text(encoding="utf-8").strip()
        for sid in deck["order"]
    )
    out = HERE / "index.html"
    out.write_text(PAGE.format(title=deck["title"], fonts=fonts, css=css, slides=slides),
                   encoding="utf-8")
    print(f"wrote {out} ({len(deck['order'])} slides)")


if __name__ == "__main__":
    main()
