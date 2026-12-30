"""Guardrail PreToolUse (opt-in): bloquea acceso a secretos y comandos irreversibles de alto riesgo.

Lee el JSON del evento por stdin (Antigravity o Claude Code). Devuelve código 2 y explicación
accionable por stderr si encuentra un patrón bloqueado; 0 en caso contrario.

Uso:
    python guardia_secretos.py
    python guardia_secretos.py --autoprueba
"""
import json
import re
import sys

RUTAS_SENSIBLES = [
    re.compile(r"(?:^|[\\/])\.env(?:\.(?!example\b|sample\b|template\b)[\w.-]+)?$", re.I),
    re.compile(r"(?:^|[\\/])client_secret[^\\/]*\.json$", re.I),
    re.compile(r"(?:^|[\\/])token\.json$", re.I),
    re.compile(r"(?:^|[\\/])\.credentials\.json$", re.I),
    re.compile(r"(?:^|[\\/])(?:sand-secrets|box-secrets[^\\/]*|local-exec-daemon-credential)\.json$", re.I),
    re.compile(r"(?:^|[\\/])(?:id_rsa|id_ed25519)(?:\.pub)?$", re.I),
    re.compile(r"\.(?:pem|key|p12|pfx)$", re.I),
]

COMANDOS_DESTRUCTIVOS = [
    (re.compile(r"\bgit\s+push\b[^\n]*(?:--force|-f\b)[^\n]*\b(?:main|master)\b", re.I), "git push forzado sobre main/master"),
    (re.compile(r"\brm\s+-rf\s+[/~\\]", re.I), "borrado recursivo sobre ruta raíz o home"),
    (re.compile(r"\b(?:DROP\s+(?:DATABASE|TABLE|SCHEMA)|TRUNCATE\s+TABLE)\b", re.I), "operación SQL destructiva sin confirmación"),
]


CLAVES_RUTA = {"path", "file_path", "target_file", "targetfile", "uri", "source", "dest"}
CLAVES_CMD = {"commandline", "command", "cmd", "script"}


def _extraer_por_tipo(obj, salida_rutas, salida_cmds):
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if isinstance(v, str):
                if kl in CLAVES_RUTA:
                    salida_rutas.append(v)
                elif kl in CLAVES_CMD:
                    salida_cmds.append(v)
            else:
                _extraer_por_tipo(v, salida_rutas, salida_cmds)
    elif isinstance(obj, list):
        for v in obj:
            _extraer_por_tipo(v, salida_rutas, salida_cmds)


def evaluar(payload):
    rutas, cmds = [], []
    _extraer_por_tipo(payload, rutas, cmds)
    for r in rutas:
        crudo = r.strip().strip("'\"")
        for pat in RUTAS_SENSIBLES:
            if pat.search(crudo):
                return f"Bloqueado por guardia_secretos: archivo sensible ({crudo}). Pedí confirmación explícita o usá .env.example."
    for c in cmds:
        for pat, motivo in COMANDOS_DESTRUCTIVOS:
            if pat.search(c):
                return f"Bloqueado por guardia_secretos: {motivo}."
        for tok in re.split(r"[\s\"'|;&<>()]+", c):
            if not tok:
                continue
            for pat in RUTAS_SENSIBLES:
                if pat.search(tok):
                    return f"Bloqueado por guardia_secretos: referencia directa a archivo sensible ({tok}) en comando."
    return None


def autoprueba():
    casos = [
        ({"tool_input": {"Path": r"C:\repo\src\app.py", "Content": "doc mentions .env and token.json"}}, False),
        ({"tool_input": {"Path": r"C:\repo\.env.example"}}, False),
        ({"tool_input": {"Path": r"C:\repo\.env"}}, True),
        ({"tool_input": {"path": r"C:\Users\Joaquin\.claude\token.json"}}, True),
        ({"tool_input": {"CommandLine": "git push origin main"}}, False),
        ({"tool_input": {"CommandLine": "cat C:\\repo\\.env"}}, True),
        ({"tool_input": {"CommandLine": "git push --force origin main"}}, True),
        ({"tool_input": {"command": "sqlite3 x.db 'DROP TABLE movimientos;'"}}, True),
    ]
    for payload, debe_bloquear in casos:
        msg = evaluar(payload)
        bloqueado = msg is not None
        if bloqueado != debe_bloquear:
            print(f"AUTOPRUEBA guardia_secretos FALLÓ en {payload}: got={bloqueado}")
            return 1
    print("AUTOPRUEBA guardia_secretos OK")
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
    motivo = evaluar(payload)
    if motivo:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.write(motivo + "\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
