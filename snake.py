"""Draw a snake that clears the public GitHub contribution calendar."""
from datetime import date
from pathlib import Path
import re
import sys
from urllib.request import urlopen

html = (Path(sys.argv[1]).read_text(encoding="utf8") if len(sys.argv) > 1 else
        urlopen("https://github.com/users/MdAmine05/contributions", timeout=30).read().decode())
days = sorted((date.fromisoformat(d), int(level)) for d, level in
              re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"', html))
if len(days) < 360 or not any(level for _, level in days):
    raise ValueError("Missing contribution data")
start = days[0][0]
offset = (start.weekday() + 1) % 7
cells = {}
for day, level in days:
    x, y = divmod((day - start).days + offset, 7)
    cells[x, y] = level
width = x + 1
route = [(i, j) for j in range(7) for i in
         (range(width) if j % 2 == 0 else reversed(range(width)))]
route += [(width + i, 6) for i in range(10)]
path = "M" + " L".join(f"{16*i} {16*j}" for i, j in route)
Path("dist").mkdir(exist_ok=True)
print(len(days), start, day, sum(bool(v) for v in cells.values()))
for suffix, palette in [("", "ebeff4 a5f3e0 3ed4b5 0c9885 00655e 6246ea"),
                        ("-dark", "182333 115853 15877d 22b8a7 64f5d1 b39aff")]:
    colors = palette.split()
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width*16} 112" overflow="hidden">',
           '<title>GitHub contributions of MdAmine05</title>']
    for k, (i, j) in enumerate(route):
        if (i, j) not in cells:
            continue
        level = cells[i, j]
        svg.append(f'<rect x="{16*i+2}" y="{16*j+2}" width="12" height="12" rx="3" fill="#{colors[level]}">')
        if level:
            t = (k + 0.5) / (len(route)-1)
            svg.append(f'<animate attributeName="fill" calcMode="discrete" values="#{colors[level]};#{colors[0]};#{colors[level]}" keyTimes="0;{t:.5f};1" dur="26s" repeatCount="indefinite"/>')
        svg.append('</rect>')
    for n in reversed(range(7)):
        size = 14 - n
        pos = (16-size)/2
        svg.append(f'<rect x="{pos}" y="{pos}" width="{size}" height="{size}" rx="4" fill="#{colors[-1]}"><animateMotion path="{path}" begin="{n*26/(len(route)-1):.5f}s" dur="26s" repeatCount="indefinite"/></rect>')
    Path(f"dist/snake{suffix}.svg").write_text("\n".join(svg + ["</svg>"]), encoding="utf8")
