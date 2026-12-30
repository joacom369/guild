"""Runner agnóstico de evals para skills: disparo, A/B ciego y ablación (cero dependencias externas).

Uso:
    python foundry/scripts/eval_skills.py disparo <skill> [--raiz DIR] [--modelo NOMBRE] [--corridas N] [--comando CMD_TPL]
    python foundry/scripts/eval_skills.py ab --skill-a PATH --skill-b PATH --tareas PATH --salida DIR [--semilla 42] [--ejecutor CMD_TPL] [--juez CMD_TPL]
    python foundry/scripts/eval_skills.py ablacion <archivo_md> [--plan-solo] [--salida DIR] [--tareas PATH --ejecutor CMD_TPL --juez CMD_TPL --semilla 42]
    python foundry/scripts/eval_skills.py --autoprueba

Compatible con empaquetar.py (subcomando disparo escribe aggregate-result.json en <skill>/evals/results/).
Los comandos plantilla pueden usar marcadores {skill}, {caso}, {skill_dir}, {prompt}, {prompt_file},
{criterio}, {salida}, {cand_x}, {cand_y}. Además se exponen variables de entorno EVAL_* con los mismos valores.
"""
import argparse
import json
import os
import random
import re
import shlex
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

RAIZ_POR_DEFECTO = Path(__file__).resolve().parents[2]


def _escribir_lf(ruta, contenido):
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(contenido)


def _slug(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:48] or "seccion"


def _separar_frontmatter(texto):
    """Devuelve (frontmatter_con_delimitadores, cuerpo) preservando frontmatter intacto."""
    norm = texto.replace("\r\n", "\n")
    if norm.startswith("---\n"):
        m = re.search(r"\n---\n", norm[4:])
        if m:
            corte = 4 + m.end()
            return norm[:corte], norm[corte:]
        if norm.endswith("\n---"):
            return norm, ""
    return "", norm


def _extraer_pedido(prompt_md):
    """Mismo recorte que empaquetar.py:pedido()."""
    partes = prompt_md.split("---", 2)
    if len(partes) == 3 and prompt_md.lstrip().startswith("---"):
        return partes[2].strip()
    return prompt_md.strip()


def _citar_valor(val):
    s = str(val)
    if os.name == "nt":
        return subprocess.list2cmdline([s])
    return shlex.quote(s)


def _correr_plantilla(plantilla, valores, env_extra=None):
    """Ejecuta un comando plantilla sustituyendo marcadores {clave} de forma segura."""
    # Si el marcador ya aparece dentro de comillas simples/dobles, reemplazamos sin volver a citar.
    cmd = plantilla
    for k, v in valores.items():
        token = "{" + k + "}"
        if token not in cmd:
            continue
        s = str(v)
        if f'"{token}"' in cmd:
            cmd = cmd.replace(f'"{token}"', '"' + s.replace('"', '\\"').replace("\r", " ").replace("\n", " ") + '"')
        elif f"'{token}'" in cmd:
            cmd = cmd.replace(f"'{token}'", "'" + s.replace("'", "'\"'\"'").replace("\r", " ").replace("\n", " ") + "'")
        else:
            cmd = cmd.replace(token, _citar_valor(s.replace("\r", " ").replace("\n", " ")))
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    for k, v in valores.items():
        env[f"EVAL_{k.upper()}"] = str(v)
    if env_extra:
        env.update({k: str(v) for k, v in env_extra.items()})
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if r.returncode != 0:
        raise RuntimeError(f"Falló el comando (rc={r.returncode}): {cmd}\nstderr: {r.stderr.strip()}")
    return r.stdout.strip()


def _parsear_disparo(salida):
    """Acepta JSON {'triggered': bool} o texto 'true'/'false'/'1'/'0'."""
    txt = salida.strip()
    if not txt:
        raise ValueError("Salida vacía del ejecutor de disparo.")
    try:
        datos = json.loads(txt)
        if isinstance(datos, dict) and isinstance(datos.get("triggered"), bool):
            return datos["triggered"]
        if isinstance(datos, bool):
            return datos
    except json.JSONDecodeError:
        pass
    bajo = txt.splitlines()[-1].strip().lower()
    if bajo in ("true", "1", "si", "sí", "yes"):
        return True
    if bajo in ("false", "0", "no"):
        return False
    raise ValueError(f"No se pudo interpretar si disparó desde: {txt[:200]!r}")


def _parsear_juez(salida):
    """Acepta JSON {'ganador': 'X'|'Y'|'TIE', 'regresion_critica': bool, 'motivo': str}."""
    txt = salida.strip()
    if not txt:
        raise ValueError("Salida vacía del juez.")
    linea = txt
    try:
        datos = json.loads(txt)
    except json.JSONDecodeError:
        # Intentar última línea JSON
        datos = json.loads(linea.splitlines()[-1])
    if not isinstance(datos, dict):
        raise ValueError(f"El juez debe devolver un objeto JSON: {txt[:200]!r}")
    ganador = str(datos.get("ganador", "")).strip().upper()
    if ganador not in ("X", "Y", "TIE"):
        raise ValueError(f"Campo 'ganador' inválido ({ganador!r}); esperado X, Y o TIE.")
    regresion = bool(datos.get("regresion_critica", False))
    motivo = str(datos.get("motivo", "")).strip()
    return {"ganador": ganador, "regresion_critica": regresion, "motivo": motivo}


def _esperado_por_nombre(caso):
    if caso.startswith("si-"):
        return True
    if caso.startswith("no-"):
        return False
    raise ValueError(f"No se puede inferir si el caso {caso!r} debe disparar (usar prefijo si- o no-).")


def cmd_disparo(args):
    raiz = Path(args.raiz).resolve()
    skill_dir = raiz / args.skill
    evals_dir = skill_dir / "evals"
    if args.corridas < 1:
        raise SystemExit("Zero-work guard: --corridas debe ser >= 1.")
    if not evals_dir.is_dir():
        raise SystemExit(f"Zero-work guard: no existe {evals_dir}.")
    prompts = sorted(evals_dir.glob("*/prompt.md"))
    if not prompts:
        raise SystemExit(f"Zero-work guard: no se encontraron casos */prompt.md en {evals_dir}.")
    if not args.comando:
        raise SystemExit("Falta --comando CMD_TPL para ejecutar la evaluación de disparo.")

    casos_out = []
    ahora = datetime.now(timezone.utc)
    started_at = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = ahora.strftime("%Y-%m-%dT%H-%M-%S-%fZ")

    with tempfile.TemporaryDirectory() as tmp:
        for p in prompts:
            caso = p.parent.name
            esperado = _esperado_por_nombre(caso)
            prompt_txt = _extraer_pedido(p.read_text(encoding="utf-8"))
            prompt_file = Path(tmp) / f"{caso}.prompt.txt"
            _escribir_lf(prompt_file, prompt_txt)
            vueltas = []
            for _ in range(args.corridas):
                out = _correr_plantilla(
                    args.comando,
                    {
                        "prompt": prompt_txt,
                        "prompt_file": str(prompt_file),
                        "skill": args.skill,
                        "caso": caso,
                        "skill_dir": str(skill_dir),
                    },
                )
                disparo = _parsear_disparo(out)
                vueltas.append({"passed": (disparo == esperado)})
            casos_out.append({
                "name": caso,
                "promptMarkdown": prompt_txt,
                "arms": {"with": vueltas},
            })

    resultado = {
        "startedAt": started_at,
        "partial": False,
        "suite": {"modelOverride": args.modelo},
        "cases": casos_out,
    }
    destino = evals_dir / "results" / stamp / "aggregate-result.json"
    _escribir_lf(destino, json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    pasadas = sum(1 for c in casos_out for v in c["arms"]["with"] if v["passed"])
    total = sum(len(c["arms"]["with"]) for c in casos_out)
    print(f"OK disparo {args.skill}: {pasadas}/{total} ({len(casos_out)} casos x {args.corridas} corridas) -> {destino}")
    return 0


def _cargar_tareas(ruta):
    p = Path(ruta)
    if p.is_file():
        datos = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(datos, list):
            raise SystemExit(f"El archivo de tareas {p} debe contener una lista JSON.")
        tareas = []
        for idx, t in enumerate(datos, 1):
            if not isinstance(t, dict) or not t.get("prompt"):
                raise SystemExit(f"Tarea inválida en índice {idx}: falta 'prompt'.")
            tareas.append({
                "id": _slug(str(t.get("id") or f"t{idx:02d}")),
                "prompt": str(t["prompt"]).strip(),
                "criterio": str(t.get("criterio", "")).strip(),
            })
        return tareas
    if p.is_dir():
        archivos = sorted(p.glob("*.md"))
        tareas = []
        for f in archivos:
            tareas.append({
                "id": _slug(f.stem),
                "prompt": _extraer_pedido(f.read_text(encoding="utf-8")),
                "criterio": "",
            })
        return tareas
    raise SystemExit(f"No existe la ruta de tareas: {p}")


def _ejecutar_ab(skill_a, skill_b, tareas, salida, semilla=42, ejecutor=None, juez=None):
    if not tareas:
        raise SystemExit("Zero-work guard: se encontraron 0 tareas para evaluación A/B.")
    skill_a = Path(skill_a).resolve()
    skill_b = Path(skill_b).resolve()
    salida = Path(salida).resolve()
    salida.mkdir(parents=True, exist_ok=True)
    ciego_dir = salida / "ciego"
    rng = random.Random(semilla)

    mapa = {}
    for t in tareas:
        if rng.random() < 0.5:
            mapa[t["id"]] = {"X": "A", "Y": "B"}
        else:
            mapa[t["id"]] = {"X": "B", "Y": "A"}
    _escribir_lf(
        salida / "mapa_ciego.json",
        json.dumps({"semilla": semilla, "asignacion": mapa}, ensure_ascii=False, indent=2) + "\n",
    )

    if not ejecutor:
        lineas = [
            "# Paquete A/B ciego (para ejecución manual o cross-modelo)",
            "",
            f"- Semilla: `{semilla}`",
            f"- Tareas: `{len(tareas)}`",
            "- Mapa real guardado en `mapa_ciego.json` (no mostrar al juez).",
            "",
        ]
        for t in tareas:
            lineas.extend([
                f"## Tarea `{t['id']}`",
                "",
                "**Prompt:**",
                t["prompt"],
                "",
            ])
            if t["criterio"]:
                lineas.extend(["**Criterio:**", t["criterio"], ""])
            lineas.extend([
                "- Slot `X`: _(pegar respuesta)_",
                "- Slot `Y`: _(pegar respuesta)_",
                "",
            ])
        paquete = salida / "paquete_ciego.md"
        _escribir_lf(paquete, "\n".join(lineas) + "\n")
        return {"modo": "paquete_manual", "tareas": len(tareas), "paquete": str(paquete)}

    ciego_dir.mkdir(parents=True, exist_ok=True)
    rutas_salidas = {}
    with tempfile.TemporaryDirectory() as tmp:
        for t in tareas:
            tid = t["id"]
            prompt_file = Path(tmp) / f"{tid}.prompt.txt"
            _escribir_lf(prompt_file, t["prompt"])
            rutas_salidas[tid] = {}
            for slot in ("X", "Y"):
                brazo = mapa[tid][slot]
                skill_path = skill_a if brazo == "A" else skill_b
                out_file = ciego_dir / f"{tid}_{slot}.txt"
                stdout = _correr_plantilla(
                    ejecutor,
                    {
                        "skill": str(skill_path),
                        "prompt": t["prompt"],
                        "prompt_file": str(prompt_file),
                        "salida": str(out_file),
                    },
                )
                if not out_file.exists():
                    _escribir_lf(out_file, stdout + ("\n" if stdout else ""))
                rutas_salidas[tid][slot] = out_file

    if not juez:
        return {"modo": "ejecutado_sin_juez", "tareas": len(tareas), "ciego_dir": str(ciego_dir)}

    gana_a = gana_b = empates = regresiones = 0
    detalle = []
    with tempfile.TemporaryDirectory() as tmp:
        for t in tareas:
            tid = t["id"]
            prompt_file = Path(tmp) / f"{tid}.prompt.txt"
            _escribir_lf(prompt_file, t["prompt"])
            # Garantía de cegamiento: sólo slots X/Y, nunca etiquetas A/B ni rutas de skill_a/skill_b.
            out_j = _correr_plantilla(
                juez,
                {
                    "prompt": t["prompt"],
                    "prompt_file": str(prompt_file),
                    "criterio": t["criterio"],
                    "cand_x": str(rutas_salidas[tid]["X"]),
                    "cand_y": str(rutas_salidas[tid]["Y"]),
                },
            )
            juicio = _parsear_juez(out_j)
            ganador_real = "TIE" if juicio["ganador"] == "TIE" else mapa[tid][juicio["ganador"]]
            if ganador_real == "A":
                gana_a += 1
            elif ganador_real == "B":
                gana_b += 1
            else:
                empates += 1
            if juicio["regresion_critica"]:
                regresiones += 1
            detalle.append({
                "id": tid,
                "ganador_ciego": juicio["ganador"],
                "ganador_real": ganador_real,
                "regresion_critica": juicio["regresion_critica"],
                "motivo": juicio["motivo"],
            })

    if regresiones > 0 or gana_a > gana_b:
        veredicto = "DROP"
    elif gana_b > gana_a and regresiones == 0:
        veredicto = "SHIP"
    else:
        veredicto = "TIE"

    resumen = {
        "veredicto": veredicto,
        "semilla": semilla,
        "tareas": len(tareas),
        "gana_a": gana_a,
        "gana_b": gana_b,
        "empates": empates,
        "regresiones_criticas": regresiones,
        "detalle": detalle,
    }
    _escribir_lf(salida / "resultado_ab.json", json.dumps(resumen, ensure_ascii=False, indent=2) + "\n")
    return resumen


def cmd_ab(args):
    tareas = _cargar_tareas(args.tareas)
    res = _ejecutar_ab(
        args.skill_a,
        args.skill_b,
        tareas,
        args.salida,
        semilla=args.semilla,
        ejecutor=args.ejecutor,
        juez=args.juez,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _dividir_secciones(cuerpo, prefijo="## "):
    """Divide Markdown en secciones ignorando encabezados dentro de bloques de código con cercas."""
    lineas = cuerpo.splitlines(keepends=True)
    posiciones = []
    en_cerca = False
    marca_cerca = ""
    for i, linea in enumerate(lineas):
        s = linea.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            m = s[:3]
            if not en_cerca:
                en_cerca = True
                marca_cerca = m
            elif m == marca_cerca:
                en_cerca = False
                marca_cerca = ""
            continue
        if not en_cerca and linea.startswith(prefijo):
            posiciones.append((i, linea.strip()))

    secciones = []
    for idx, (ini, titulo) in enumerate(posiciones):
        fin = posiciones[idx + 1][0] if idx + 1 < len(posiciones) else len(lineas)
        texto = "".join(lineas[ini:fin])
        secciones.append({
            "indice": idx + 1,
            "nivel": prefijo.strip(),
            "titulo": titulo.lstrip("#").strip(),
            "inicio": ini,
            "fin": fin,
            "lineas": fin - ini,
            "bytes": len(texto.encode("utf-8")),
            "texto": texto,
        })
    return lineas, secciones


def _analizar_ablacion(archivo_md):
    crudo = Path(archivo_md).read_text(encoding="utf-8")
    front, cuerpo = _separar_frontmatter(crudo)
    lineas, secciones = _dividir_secciones(cuerpo, "## ")
    if len(secciones) < 2:
        lineas, secciones = _dividir_secciones(cuerpo, "### ")
    return front, lineas, secciones


def cmd_ablacion(args):
    archivo = Path(args.archivo_md).resolve()
    if not archivo.is_file():
        raise SystemExit(f"No existe el archivo: {archivo}")
    front, lineas, secciones = _analizar_ablacion(archivo)
    if not secciones:
        raise SystemExit(f"Zero-work guard: no se encontraron secciones ##/### para ablación en {archivo}.")

    total_lineas = max(len(lineas), 1)
    ordenadas = sorted(secciones, key=lambda s: (-s["lineas"], s["indice"]))
    if args.plan_solo or not args.salida:
        print(f"# Plan de ablación: {archivo.name} ({len(lineas)} líneas de cuerpo, {len(secciones)} secciones)\n")
        print("| # | Sección | Líneas | % cuerpo | Bytes |\n|---|---|---|---|---|")
        for s in ordenadas:
            pct = 100.0 * s["lineas"] / total_lineas
            print(f"| {s['indice']} | {s['titulo']} | {s['lineas']} | {pct:.1f}% | {s['bytes']} |")
        return 0

    salida = Path(args.salida).resolve()
    salida.mkdir(parents=True, exist_ok=True)
    candidatos = []
    for s in secciones:
        sin_seccion = "".join(lineas[:s["inicio"]] + lineas[s["fin"]:])
        nombre = f"{s['indice']:02d}_sin_{_slug(s['titulo'])}.md"
        ruta_cand = salida / nombre
        _escribir_lf(ruta_cand, front + sin_seccion)
        candidatos.append((s, ruta_cand))

    resumen = {
        "archivo": str(archivo),
        "lineas_cuerpo": len(lineas),
        "secciones": [],
    }
    tiene_ab = bool(args.tareas and args.ejecutor and args.juez)
    tareas = _cargar_tareas(args.tareas) if tiene_ab else None

    for s, ruta_cand in candidatos:
        entrada = {
            "indice": s["indice"],
            "titulo": s["titulo"],
            "lineas": s["lineas"],
            "bytes": s["bytes"],
            "candidato": str(ruta_cand),
        }
        if tiene_ab:
            sub_dir = salida / f"ab_{s['indice']:02d}_{_slug(s['titulo'])}"
            res_ab = _ejecutar_ab(
                archivo,
                ruta_cand,
                tareas,
                sub_dir,
                semilla=args.semilla,
                ejecutor=args.ejecutor,
                juez=args.juez,
            )
            entrada["veredicto_ab"] = res_ab["veredicto"]
            entrada["estado"] = (
                "ZERO_LIFT (candidata a podar)" if res_ab["veredicto"] in ("SHIP", "TIE") else "CONSERVAR"
            )
        else:
            entrada["estado"] = "GENERADA_SIN_EVAL"
        resumen["secciones"].append(entrada)

    _escribir_lf(salida / "ablacion_resumen.json", json.dumps(resumen, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
    return 0


def autoprueba():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)

        # 1. Prueba disparo + compatibilidad exacta con empaquetar.corridas()
        raiz_mock = t / "repo"
        skill_dir = raiz_mock / "demo"
        (skill_dir / "evals" / "si-caso").mkdir(parents=True)
        (skill_dir / "evals" / "no-caso").mkdir(parents=True)
        _escribir_lf(skill_dir / "SKILL.md", "---\nname: demo\ndescription: Demo.\n---\n\n# Demo\n")
        _escribir_lf(skill_dir / "evals" / "si-caso" / "prompt.md", "---\nname: si-caso\n---\n\nProbá esto\n")
        _escribir_lf(skill_dir / "evals" / "no-caso" / "prompt.md", "---\nname: no-caso\n---\n\nOtra cosa\n")

        mock_disparo = t / "mock_disparo.py"
        _escribir_lf(
            mock_disparo,
            "import json, sys\n"
            "caso = sys.argv[1]\n"
            "print(json.dumps({'triggered': caso.startswith('si-')}))\n",
        )
        ns_d = argparse.Namespace(
            skill="demo",
            raiz=str(raiz_mock),
            modelo="mock-model",
            corridas=3,
            comando=f"{sys.executable} {mock_disparo} {{caso}}",
        )
        assert cmd_disparo(ns_d) == 0

        sys.path.insert(0, str(RAIZ_POR_DEFECTO))
        import empaquetar
        hallado = empaquetar.corridas(skill_dir, "mock-model")
        assert set(hallado.keys()) == {"si-caso", "no-caso"}, f"Claves inesperadas: {hallado}"
        assert hallado["si-caso"][-1][1:] == (3, 3), f"si-caso falló: {hallado['si-caso']}"
        assert hallado["no-caso"][-1][1:] == (3, 3), f"no-caso falló: {hallado['no-caso']}"

        # Zero-work guard en disparo con evals vacío
        skill_vacia = raiz_mock / "vacia"
        (skill_vacia / "evals").mkdir(parents=True)
        try:
            cmd_disparo(argparse.Namespace(
                skill="vacia", raiz=str(raiz_mock), modelo="m", corridas=1, comando="echo true"
            ))
            raise AssertionError("disparo debió fallar con 0 casos")
        except SystemExit:
            pass

        # 2. Prueba A/B ciego: verificar que el juez nunca recibe nombres de skill A/B y desenmascarado exacto
        skill_a = t / "skill-a-secreto.md"
        skill_b = t / "skill-b-secreto.md"
        _escribir_lf(skill_a, "---\nname: a\ndescription: A.\n---\n\n# A\n")
        _escribir_lf(skill_b, "---\nname: b\ndescription: B.\n---\n\n# B\n")
        tareas = [
            {"id": "t1", "prompt": "Resolver caso 1", "criterio": "exactitud"},
            {"id": "t2", "prompt": "Resolver caso 2", "criterio": "claridad"},
        ]

        mock_exec = t / "mock_exec.py"
        _escribir_lf(
            mock_exec,
            "import pathlib, sys\n"
            "skill, out = sys.argv[1], sys.argv[2]\n"
            "tag = 'MARCA_B' if 'skill-b-secreto' in skill else 'MARCA_A'\n"
            "pathlib.Path(out).write_text(tag + '\\n', encoding='utf-8')\n",
        )
        # Juez verifica ausencia de fugas y elige ganador según modo
        mock_juez = t / "mock_juez.py"
        _escribir_lf(
            mock_juez,
            "import json, pathlib, sys\n"
            "modo, fx, fy = sys.argv[1], sys.argv[2], sys.argv[3]\n"
            "for arg in (fx, fy):\n"
            "    assert 'skill-a-secreto' not in arg and 'skill-b-secreto' not in arg, f'Fuga de nombre: {arg}'\n"
            "tx = pathlib.Path(fx).read_text(encoding='utf-8')\n"
            "ty = pathlib.Path(fy).read_text(encoding='utf-8')\n"
            "if modo == 'b_gana':\n"
            "    g = 'X' if 'MARCA_B' in tx else 'Y'\n"
            "    print(json.dumps({'ganador': g, 'regresion_critica': False, 'motivo': 'B superior'}))\n"
            "elif modo == 'a_gana':\n"
            "    g = 'X' if 'MARCA_A' in tx else 'Y'\n"
            "    print(json.dumps({'ganador': g, 'regresion_critica': False, 'motivo': 'A superior'}))\n"
            "elif modo == 'regresion':\n"
            "    g = 'X' if 'MARCA_B' in tx else 'Y'\n"
            "    print(json.dumps({'ganador': g, 'regresion_critica': True, 'motivo': 'regresion'}))\n"
            "else:\n"
            "    print(json.dumps({'ganador': 'TIE', 'regresion_critica': False, 'motivo': 'empate'}))\n",
        )

        exec_tpl = f"{sys.executable} {mock_exec} {{skill}} {{salida}}"
        for modo, esperado in (("b_gana", "SHIP"), ("a_gana", "DROP"), ("regresion", "DROP"), ("tie", "TIE")):
            res = _ejecutar_ab(
                skill_a, skill_b, tareas, t / f"ab_{modo}",
                semilla=42, ejecutor=exec_tpl,
                juez=f"{sys.executable} {mock_juez} {modo} {{cand_x}} {{cand_y}}",
            )
            assert res["veredicto"] == esperado, f"Modo {modo}: dio {res['veredicto']}, esperaba {esperado}"

        # 3. Prueba ablación: frontmatter intacto y detección ZERO_LIFT
        doc = t / "regla.md"
        _escribir_lf(
            doc,
            "---\nname: regla\ndescription: Prueba ablación.\n---\n\n"
            "# Regla\n\n"
            "## Esencial\n"
            "Mantener siempre esto.\n"
            "```md\n## Falso encabezado dentro de codigo\n```\n\n"
            "## Sobrante\n"
            "Texto de relleno sin impacto.\n",
        )
        tareas_json = t / "tareas.json"
        _escribir_lf(tareas_json, json.dumps(tareas, ensure_ascii=False))
        # El ejecutor de ablación lee el archivo de skill; si falta "Sobrante" igual mantiene Esencial
        mock_exec_abl = t / "mock_exec_abl.py"
        _escribir_lf(
            mock_exec_abl,
            "import pathlib, sys\n"
            "txt = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')\n"
            "out = pathlib.Path(sys.argv[2])\n"
            "out.write_text('OK_ESENCIAL\\n' if 'Mantener siempre esto.' in txt else 'ROTO\\n', encoding='utf-8')\n",
        )
        mock_juez_abl = t / "mock_juez_abl.py"
        _escribir_lf(
            mock_juez_abl,
            "import json, pathlib, sys\n"
            "tx = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')\n"
            "ty = pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')\n"
            "if tx == ty:\n"
            "    print(json.dumps({'ganador': 'TIE', 'regresion_critica': False, 'motivo': 'sin cambio'}))\n"
            "elif 'ROTO' in ty:\n"
            "    print(json.dumps({'ganador': 'X', 'regresion_critica': True, 'motivo': 'roto'}))\n"
            "else:\n"
            "    print(json.dumps({'ganador': 'Y', 'regresion_critica': True, 'motivo': 'roto'}))\n",
        )
        sal_abl = t / "abl_out"
        ns_a = argparse.Namespace(
            archivo_md=str(doc),
            plan_solo=False,
            salida=str(sal_abl),
            tareas=str(tareas_json),
            ejecutor=f"{sys.executable} {mock_exec_abl} {{skill}} {{salida}}",
            juez=f"{sys.executable} {mock_juez_abl} {{cand_x}} {{cand_y}}",
            semilla=7,
        )
        assert cmd_ablacion(ns_a) == 0
        resumen_abl = json.loads((sal_abl / "ablacion_resumen.json").read_text(encoding="utf-8"))
        assert len(resumen_abl["secciones"]) == 2, f"Ignoró cerca de código? {resumen_abl['secciones']}"
        estados = {s["titulo"]: s["estado"] for s in resumen_abl["secciones"]}
        assert estados["Esencial"] == "CONSERVAR", estados
        assert estados["Sobrante"] == "ZERO_LIFT (candidata a podar)", estados
        cand_sin_sobrante = Path(resumen_abl["secciones"][1]["candidato"]).read_text(encoding="utf-8")
        assert cand_sin_sobrante.startswith("---\nname: regla\ndescription: Prueba ablación.\n---\n")

    print("AUTOPRUEBA eval_skills.py OK")
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args_raw = sys.argv[1:] if argv is None else list(argv)
    if args_raw == ["--autoprueba"]:
        return autoprueba()

    parser = argparse.ArgumentParser(description="Runner agnóstico de evals para skills (disparo, A/B ciego, ablación).")
    parser.add_argument("--autoprueba", action="store_true", help="corre la autoprueba determinista")
    sub = parser.add_subparsers(dest="subcomando")

    p_disp = sub.add_parser("disparo", help="eval de disparo compatible con empaquetar.py")
    p_disp.add_argument("skill")
    p_disp.add_argument("--raiz", default=str(RAIZ_POR_DEFECTO))
    p_disp.add_argument("--modelo", default="agnostic")
    p_disp.add_argument("--corridas", type=int, default=3)
    p_disp.add_argument("--comando", required=False)

    p_ab = sub.add_parser("ab", help="eval A/B ciego entre dos versiones de una skill")
    p_ab.add_argument("--skill-a", required=True)
    p_ab.add_argument("--skill-b", required=True)
    p_ab.add_argument("--tareas", required=True)
    p_ab.add_argument("--salida", required=True)
    p_ab.add_argument("--semilla", type=int, default=42)
    p_ab.add_argument("--ejecutor", default=None)
    p_ab.add_argument("--juez", default=None)

    p_abl = sub.add_parser("ablacion", help="plan y candidatos de poda por sección")
    p_abl.add_argument("archivo_md")
    p_abl.add_argument("--plan-solo", action="store_true")
    p_abl.add_argument("--salida", default=None)
    p_abl.add_argument("--tareas", default=None)
    p_abl.add_argument("--ejecutor", default=None)
    p_abl.add_argument("--juez", default=None)
    p_abl.add_argument("--semilla", type=int, default=42)

    args = parser.parse_args(args_raw)
    if args.autoprueba:
        return autoprueba()
    if args.subcomando == "disparo":
        return cmd_disparo(args)
    if args.subcomando == "ab":
        return cmd_ab(args)
    if args.subcomando == "ablacion":
        return cmd_ablacion(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
