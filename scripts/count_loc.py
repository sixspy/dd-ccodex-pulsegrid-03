from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
skip = {".venv", "node_modules", "__pycache__", ".git", "data"}
n = 0
for p in ROOT.rglob("*"):
    if not p.is_file():
        continue
    if any(s in p.parts for s in skip):
        continue
    if p.suffix.lower() not in {".py", ".js", ".html", ".css", ".json"}:
        continue
    if "vue.global" in p.name:
        continue
    try:
        n += len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
    except OSError:
        pass
print(n)
if n < 3000:
    raise SystemExit(f"LOC {n} < 3000")
