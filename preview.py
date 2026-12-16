# -*- coding: utf-8 -*-
"""Writes p_<time>.html (inline SVG frozen at given time) for frame rendering."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
svg = open(os.path.join(HERE, "robomaster-race.svg"), encoding="utf-8").read()
times = sys.argv[1:] or ["0", "3.2", "5.5", "7.8", "9.2", "10.0", "11.2", "11.8"]
for raw in times:
    try:
        t = float(raw)
    except ValueError:
        continue
    name = f"t{raw}".replace(".", "_")
    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>race preview {raw}</title>
<style>
  html, body {{ margin: 0; padding: 0; background: #03041a; overflow: hidden; }}
  svg {{ display: block; width: 1600px; height: 900px; }}
</style>
</head>
<body>
{svg}
<script>
  const root = document.querySelector("svg");
  root.pauseAnimations();
  root.setCurrentTime({t});
  document.title = "frame-{name}";
</script>
</body>
</html>
"""
    open(os.path.join(HERE, name + ".html"), "w", encoding="utf-8").write(html)
    print("wrote", name + ".html")
