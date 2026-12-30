"""Hook PostToolUse (opt-in): chequeo rápido determinista tras editar .py, .js/.mjs o .json.

Uso:
    python chequeo_rapido.py
    python chequeo_rapido.py --autoprueba
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CLAVES_RUTA = ("Path", "path", "file_path", "target_file")


def _buscar_ruta(obj):
    if isinstance(obj, dict):
        for k in CLAVES_RUTA:
            if isinstance(obj.get(k), str) and obj[k].strip():
                return obj[k].strip()
        for v in obj.values():
            r = _buscar_ruta(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _buscar_ruta(v)
            if r:
                return r
    return None


def verificar_archivo(ruta):
    p = Path(ruta)
    if not p.is_file():
        return None
    suf = p.suffix.lower()
    if suf in {".py", ".js", ".mjs", ".json", ".md"}:
        try:
            p.read_bytes().decode("utf-8")
        except UnicodeDecodeError as e:
            return f"Codificación UTF-8 inválida en {p.name}: {e}"
    if suf == ".py":
        r = subprocess.run([sys.executable, "-m", "py_compile", str(p)], capture_output=True, text=True)
        if r.returncode != 0:
            return f"py_compile falló en {p.name}: {(r.stderr or r.stdout).strip()[:300]}"
    elif suf in (".js", ".mjs"):
        node = shutil.which("node")
        if node:
            r = subprocess.run([node, "--check", str(p)], capture_output=True, text=True)
            if r.returncode != 0:
                return f"node --check falló en {p.name}: {(r.stderr or r.stdout).strip()[:300]}"
    elif suf == ".json":
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            return f"JSON inválido en {p.name}: {e}"
    return None


def autoprueba():
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        ok_py = d / "ok.py"
        bad_py = d / "bad.py"
        bad_json = d / "bad.json"
        ok_py.write_text("x = 1 + 1\n", encoding="utf-8")
        bad_py.write_text("def broken(:\n", encoding="utf-8")
        bad_json.write_text("{bad", encoding="utf-8")
        bad_utf8 = d / "bad_utf8.py"
        bad_utf8.write_bytes(b"x = '\xe1'\n")
        if verificar_archivo(ok_py) is not None:
            print("FALLÓ ok_py")
            return 1
        if verificar_archivo(bad_py) is None or verificar_archivo(bad_json) is None:
            print("FALLÓ detección de sintaxis inválida")
            return 1
        if verificar_archivo(bad_utf8) is None:
            print("FALLÓ detección de UTF-8 inválido")
            return 1
    print("AUTOPRUEBA chequeo_rapido OK")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if "--autoprueba" in sys.argv[1:]:
        return autoprueba()
    crudo = sys.stdin.read().strip()
    if not crudo:
        return 0
    try:
        payload = json.loads(crudo)
    except json.JSONDecodeError:
        return 0
    ruta = _buscar_ruta(payload)
    if not ruta:
        return 0
    err = verificar_archivo(ruta)
    if err:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.write(err + "\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
