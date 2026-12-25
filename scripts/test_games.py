#!/usr/bin/env python3
"""ローカル検証: game1-5.htmlとindex.htmlの存在、参照画像の実在、JS構文チェック(node --check)。"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = True
for name in ["index.html"] + [f"game{i}.html" for i in range(1, 6)]:
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        print("MISSING", name); ok = False; continue
    html = open(path).read()
    for ref in sorted(set(re.findall(r"assets/[\w.\-]+", html))):
        exists = os.path.exists(os.path.join(ROOT, ref))
        print(name, ref, "OK" if exists else "MISSING")
        ok = ok and exists
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)
    for i, js in enumerate(scripts):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(js); tmp = f.name
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
        print(name, f"script{i}", "syntax OK" if r.returncode == 0 else "SYNTAX ERROR\n" + r.stderr[:500])
        ok = ok and r.returncode == 0
print("ALL OK" if ok else "FAILURES FOUND")
sys.exit(0 if ok else 1)
