import io
import json
import os
import shutil
import sys
import time
import traceback
import urllib.request
import zipfile

BASE_DIR = ""
PROJECTS_DIR = ""
PACKAGES_DIR = ""
REPL_GLOBALS = {"__name__": "__main__"}

STARTER_PROJECTS = {
    "hello_numpy.py": 'import sys\nimport numpy as np\n\nprint("Python Version:", sys.version.split()[0])\nprint("NumPy Version:", np.__version__)\n\narr = np.array([10, 20, 30, 40, 50])\nprint("Array:", arr)\nprint("Mean:", np.mean(arr))\nprint("Squared:", arr ** 2)\n',
    "snake_game.py": '# Classic Snake Game -> runs on the built-in GAME / GUI stage!\nGAME_HTML = \'\'\'\n<div style="text-align:center;font-family:monospace;color:#f5d77f;">\n  <div id="sc" style="font-size:18px;margin-bottom:8px;">Score: 0</div>\n  <canvas id="c" width="300" height="300" style="background:#0b0e14;border:2px solid #d4af37;border-radius:10px;"></canvas>\n  <div style="margin-top:10px;display:grid;grid-template-columns:repeat(3,70px);gap:6px;justify-content:center;">\n    <div></div><button onclick="dir(0,-1)" style="padding:12px;border-radius:8px;background:#1f2937;color:#fff;border:none;">▲</button><div></div>\n    <button onclick="dir(-1,0)" style="padding:12px;border-radius:8px;background:#1f2937;color:#fff;border:none;">◀</button>\n    <button onclick="reset()" style="padding:12px;border-radius:8px;background:#d4af37;color:#000;border:none;font-weight:bold;">↻</button>\n    <button onclick="dir(1,0)" style="padding:12px;border-radius:8px;background:#1f2937;color:#fff;border:none;">▶</button>\n    <div></div><button onclick="dir(0,1)" style="padding:12px;border-radius:8px;background:#1f2937;color:#fff;border:none;">▼</button><div></div>\n  </div>\n</div>\n<script>\n  const ctx = document.getElementById("c").getContext("2d");\n  const G = 15, S = 20;\n  let snake, food, dx, dy, score, over;\n  function reset() {\n    snake = [{x:7,y:7},{x:6,y:7},{x:5,y:7}];\n    dx = 1; dy = 0; score = 0; over = false;\n    food = {x: Math.floor(Math.random()*G), y: Math.floor(Math.random()*G)};\n    document.getElementById("sc").textContent = "Score: 0";\n  }\n  function dir(nx, ny) { if (nx !== -dx || ny !== -dy) { dx = nx; dy = ny; } }\n  reset();\n  setInterval(() => {\n    if (over) return;\n    const h = {x: (snake[0].x + dx + G) % G, y: (snake[0].y + dy + G) % G};\n    if (snake.some(p => p.x === h.x && p.y === h.y)) {\n      over = true; document.getElementById("sc").textContent = "GAME OVER! Score: " + score; return;\n    }\n    snake.unshift(h);\n    if (h.x === food.x && h.y === food.y) {\n      score += 10; document.getElementById("sc").textContent = "Score: " + score;\n      food = {x: Math.floor(Math.random()*G), y: Math.floor(Math.random()*G)};\n    } else snake.pop();\n    ctx.fillStyle = "#0b0e14"; ctx.fillRect(0,0,300,300);\n    ctx.fillStyle = "#ef4444"; ctx.fillRect(food.x*S, food.y*S, S-2, S-2);\n    snake.forEach((p, i) => {\n      ctx.fillStyle = i === 0 ? "#f5d77f" : "#22c55e";\n      ctx.fillRect(p.x*S, p.y*S, S-2, S-2);\n    });\n  }, 150);\n</script>\n\'\'\'\nshow_gui(GAME_HTML)\nprint("Snake Game launched on GAME / GUI tab!")\n',
    "numpy_plot.py": '# Generate a sine wave with NumPy and render it on the GUI stage\nimport numpy as np\n\nx = np.linspace(0, 4 * np.pi, 120)\ny = np.sin(x) * np.exp(-x / 10)\npts = " ".join(f"{i*2.5:.1f},{100 - val*80:.1f}" for i, val in enumerate(y))\n\nsvg = f\'\'\'\n<div style="text-align:center;color:#f5d77f;font-family:monospace;">\n  <h3>NumPy Damped Sine Wave</h3>\n  <svg width="310" height="200" style="background:#0b0e14;border:1px solid #d4af37;border-radius:10px;">\n    <polyline fill="none" stroke="#38bdf8" stroke-width="2.5" points="{pts}" />\n  </svg>\n  <p style="color:#9ca3af;">Max: {y.max():.3f} | Min: {y.min():.3f}</p>\n</div>\n\'\'\'\nshow_gui(svg)\nprint("Plot rendered! Peak value:", round(float(y.max()), 4))\n',
}


def init_workspace(files_dir):
    global BASE_DIR, PROJECTS_DIR, PACKAGES_DIR
    BASE_DIR = os.path.join(files_dir, "workspace")
    PROJECTS_DIR = os.path.join(BASE_DIR, "projects")
    PACKAGES_DIR = os.path.join(BASE_DIR, "site_packages")
    os.makedirs(PROJECTS_DIR, exist_ok=True)
    os.makedirs(PACKAGES_DIR, exist_ok=True)

    if PACKAGES_DIR not in sys.path:
        sys.path.insert(0, PACKAGES_DIR)

    if not os.listdir(PROJECTS_DIR):
        for name, content in STARTER_PROJECTS.items():
            with open(os.path.join(PROJECTS_DIR, name), "w", encoding="utf-8") as f:
                f.write(content)


def list_projects():
    return json.dumps(sorted(os.listdir(PROJECTS_DIR)))


def load_project(name):
    path = os.path.join(PROJECTS_DIR, name)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def save_project(name, code):
    path = os.path.join(PROJECTS_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(code)


def create_project(name):
    name = name.strip()
    if not name:
        return json.dumps({"ok": False})
    if not name.endswith(".py"):
        name += ".py"
    path = os.path.join(PROJECTS_DIR, name)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'# Project: {name}\nprint("Hello from {name}!")\n')
    return json.dumps({"ok": True, "name": name})


def delete_project(name):
    files = os.listdir(PROJECTS_DIR)
    if len(files) <= 1:
        return json.dumps({"ok": False, "error": "Cannot delete the last project."})
    path = os.path.join(PROJECTS_DIR, name)
    if os.path.exists(path):
        os.remove(path)
    return json.dumps({"ok": True})


def run_code(filename, code):
    save_project(filename, code)
    start = time.time()
    buf = io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout = sys.stderr = buf
    gui_html = None
    is_err = False

    def show_gui(html_str):
        nonlocal gui_html
        gui_html = str(html_str)

    env = {
        "__name__": "__main__",
        "__file__": os.path.join(PROJECTS_DIR, filename),
        "show_gui": show_gui,
    }
    try:
        exec(code, env)
    except Exception:
        is_err = True
        traceback.print_exc()
    finally:
        sys.stdout, sys.stderr = old_out, old_err

    elapsed = round(time.time() - start, 3)
    return json.dumps({
        "output": buf.getvalue() or f"Done in {elapsed}s (No output).",
        "error": is_err,
        "time": elapsed,
        "gui": gui_html,
    })


def run_terminal(cmd):
    cmd = cmd.strip()
    if not cmd:
        return ""
    parts = cmd.split()

    if cmd == "help":
        return (
            "Commands:\n"
            "  pip install <pkg>   Install pure-Python package from PyPI\n"
            "  pip list            List installed user packages\n"
            "  pip uninstall <pkg> Remove a user package\n"
            "  ls                  List project files\n"
            "  python <file.py>    Run a project file\n"
            "  clear               Clear terminal\n"
            "Or type any Python expression directly."
        )
    if cmd == "ls":
        return "\n".join(sorted(os.listdir(PROJECTS_DIR)))
    if len(parts) >= 2 and parts[0] == "python":
        fpath = os.path.join(PROJECTS_DIR, parts[1])
        if not os.path.exists(fpath):
            return f"File not found: {parts[1]}"
        with open(fpath, "r", encoding="utf-8") as f:
            res = json.loads(run_code(parts[1], f.read()))
        return res["output"]
    if parts[0] == "pip":
        return _handle_pip(parts[1:])

    buf = io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout = sys.stderr = buf
    try:
        try:
            val = eval(cmd, REPL_GLOBALS)
            if val is not None:
                print(repr(val))
        except SyntaxError:
            exec(cmd, REPL_GLOBALS)
    except Exception:
        traceback.print_exc()
    finally:
        sys.stdout, sys.stderr = old_out, old_err
    return buf.getvalue().strip()


def _handle_pip(args):
    if not args:
        return "Usage: pip install <pkg> | pip list | pip uninstall <pkg>"
    sub = args[0]
    if sub == "list":
        items = sorted(os.listdir(PACKAGES_DIR))
        return "User packages:\n" + ("\n".join(items) if items else "(empty)")
    if sub == "uninstall" and len(args) >= 2:
        target = args[1].lower()
        removed = 0
        for item in os.listdir(PACKAGES_DIR):
            if item.lower().startswith(target):
                full = os.path.join(PACKAGES_DIR, item)
                if os.path.isdir(full):
                    shutil.rmtree(full)
                else:
                    os.remove(full)
                removed += 1
        return f"Removed {removed} item(s)." if removed else f"Package '{target}' not found."
    if sub == "install" and len(args) >= 2:
        pkg = args[1]
        try:
            url = f"https://pypi.org/pypi/{pkg}/json"
            with urllib.request.urlopen(url, timeout=15) as resp:
                meta = json.loads(resp.read().decode("utf-8"))
            wheel_url = None
            for u in meta.get("urls", []):
                fn = u.get("filename", "")
                if fn.endswith("py3-none-any.whl") or fn.endswith("py2.py3-none-any.whl"):
                    wheel_url = u["url"]
                    break
            if not wheel_url:
                return f"'{pkg}' requires compiled C/C++ extensions. Add it to app/build.gradle pip block to bundle it."
            tmp_whl = os.path.join(BASE_DIR, f"{pkg}.whl")
            urllib.request.urlretrieve(wheel_url, tmp_whl)
            with zipfile.ZipFile(tmp_whl, "r") as zf:
                zf.extractall(PACKAGES_DIR)
            os.remove(tmp_whl)
            return f"Successfully installed {pkg}! You can now 'import {pkg}'."
        except Exception as e:
            return f"Install failed: {e}"
    return "Unknown pip command."
