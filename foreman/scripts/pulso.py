"""Pulso ejecutable de foreman: lee registros del ambiente y estado del proyecto sin depender del modelo.

Uso:
    python pulso.py --resumen [--registros ~/.foreman] [--proyecto RUTA]
    python pulso.py --hook-antigravity [--registros ~/.foreman]
    python pulso.py --hook-claude [--registros ~/.foreman]
    python pulso.py --cierre --proyecto RUTA [--registros ~/.foreman] [--estricto] [--hoy YYYY-MM-DD]
    python pulso.py --autoprueba
"""
import argparse
import json
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

CERRADAS = ("aplicada", "descartada", "completada", "hecha", "registrada", "charlada")
FECHA_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
PROYECTO_RE = re.compile(r"^\s*-\s+([^→\n]+?)\s*→\s*(.+?)\s*$")


def _tabla(texto):
    filas = []
    encabezado = None
    for linea in texto.splitlines():
        s = linea.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        celdas = [c.strip() for c in s.strip("|").split("|")]
        if all(c and set(c) <= set("-: ") for c in celdas):
            continue
        if encabezado is None:
            encabezado = [c.lower() for c in celdas]
            continue
        filas.append(dict(zip(encabezado, celdas)))
    return filas


def _clasificar_ideas(ruta):
    if not ruta.exists():
        return {"activas": [], "backlog": [], "total": 0}
    activas, backlog = [], []
    filas = _tabla(ruta.read_text(encoding="utf-8", errors="replace"))
    for f in filas:
        est_key = next((k for k in f if "estado" in k), None)
        estado = (f.get(est_key, "") if est_key else "").lower().strip()
        if any(estado.startswith(c) or f" {c}" in estado for c in CERRADAS):
            continue
        if "backlog" in estado:
            backlog.append(f)
        elif estado:
            activas.append(f)
    return {"activas": activas, "backlog": backlog, "total": len(filas)}


def _mediciones_vencidas(ruta, hoy):
    if not ruta.exists():
        return []
    vencidas = []
    for f in _tabla(ruta.read_text(encoding="utf-8", errors="replace")):
        med = (f.get("medición") or f.get("medicion") or "").lower()
        if any(med.startswith(k) for k in ("verificada", "cerrada", "descartada")):
            continue
        fechas = FECHA_RE.findall((f.get("predicción (fechada)") or f.get("prediccion (fechada)") or "") + " " + med)
        for ft in fechas:
            try:
                if date.fromisoformat(ft) < hoy:
                    vencidas.append({"nombre": f.get("automatización") or f.get("automatizacion") or "?", "fecha": ft})
                    break
            except ValueError:
                pass
    return vencidas


def _delegaciones(ruta, hoy_str):
    if not ruta.exists():
        return {"sin_comprobacion": 0, "sin_uso": 0, "hoy_incompletas": 0}
    sin_comp, sin_uso, hoy_inc = 0, 0, 0
    for f in _tabla(ruta.read_text(encoding="utf-8", errors="replace")):
        comp = (f.get("comprobación") or f.get("comprobacion") or "").strip()
        uso = (f.get("¿se usó?") or f.get("se uso") or f.get("usado") or "").strip()
        costo = (f.get("costo (est. / real / cuota %)") or f.get("costo") or "").strip()
        fecha = (f.get("fecha") or "").strip()
        if not comp:
            sin_comp += 1
        if not uso:
            sin_uso += 1
        if fecha == hoy_str and (not comp or not uso or not costo):
            hoy_inc += 1
    return {"sin_comprobacion": sin_comp, "sin_uso": sin_uso, "hoy_incompletas": hoy_inc}


def _proyectos_ambiente(ruta):
    if not ruta.exists():
        return []
    salida, en_bloque = [], False
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        if linea.strip().startswith("- Proyectos"):
            en_bloque = True
            continue
        if en_bloque and linea.strip().startswith("- ") and not linea.startswith(("  ", "\t")):
            en_bloque = False
        if not en_bloque:
            continue
        m = PROYECTO_RE.match(linea)
        if m:
            nombre, dest = m.group(1).strip(), Path(m.group(2).strip())
            existe = dest.exists()
            tiene_estado = (dest / "ESTADO.md").is_file() if existe else False
            salida.append({"nombre": nombre, "ruta": str(dest), "existe": existe, "estado": tiene_estado})
    return salida


def _estado_proyecto(proyecto, hoy_str):
    p = Path(proyecto)
    estado = p / "ESTADO.md"
    if not estado.is_file():
        return {"existe": False, "ultimo_tramo": None, "tramo_hoy": False}
    txt = estado.read_text(encoding="utf-8", errors="replace")
    tramos = re.findall(r"(?m)^-\s*(\d{4}-\d{2}-\d{2})\b", txt)
    ultimo = max(tramos) if tramos else None
    return {"existe": True, "ultimo_tramo": ultimo, "tramo_hoy": hoy_str in tramos}


def _lecciones_shift_left(ruta, umbral=2):
    if not ruta.exists():
        return []
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8", errors="replace"))
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(datos, list):
        return []
    candidatas = []
    for item in datos:
        if not isinstance(item, dict) or item.get("estado") != "activa":
            continue
        historia = item.get("historia") or []
        reps = sum(1 for h in historia if isinstance(h, dict) and h.get("resultado") == "repitio")
        if reps >= umbral:
            candidatas.append({
                "id": item.get("id", "?"),
                "duena": item.get("duena", "?"),
                "repeticiones": reps,
                "leccion": item.get("leccion", ""),
            })
    return candidatas


def relevar(registros, proyecto=None, hoy=None):
    hoy = hoy or date.today()
    hoy_str = hoy.isoformat()
    reg = Path(registros)
    ideas = _clasificar_ideas(reg / "IDEAS.md")
    vencidas = _mediciones_vencidas(reg / "AUTOMATIZACIONES.md", hoy)
    deleg = _delegaciones(reg / "DELEGACIONES.md", hoy_str)
    proyectos = _proyectos_ambiente(reg / "ambiente.md")
    proj = _estado_proyecto(proyecto, hoy_str) if proyecto else None
    sl = _lecciones_shift_left(reg / "LECCIONES.json")
    return {
        "hoy": hoy_str,
        "ideas_activas": len(ideas["activas"]),
        "ideas_backlog": len(ideas["backlog"]),
        "ideas_total": ideas["total"],
        "vencidas": vencidas,
        "delegaciones": deleg,
        "proyectos_rotos": [x["nombre"] for x in proyectos if not x["existe"]],
        "proyectos_sin_estado": [x["nombre"] for x in proyectos if x["existe"] and not x["estado"]],
        "shift_left_candidatas": sl,
        "proyecto": proj,
    }


def mensaje_corto(d):
    partes = []
    if d["ideas_activas"]:
        partes.append(f"{d['ideas_activas']} ideas abiertas/propuestas en IDEAS.md")
    if d["ideas_backlog"]:
        partes.append(f"{d['ideas_backlog']} en backlog")
    if d["vencidas"]:
        nombres = ", ".join(v["nombre"] for v in d["vencidas"])
        partes.append(f"medición vencida ({nombres})")
    if d["proyectos_rotos"]:
        partes.append(f"carpetas ausentes en ambiente.md: {', '.join(d['proyectos_rotos'])}")
    sl = d.get("shift_left_candidatas") or []
    if sl:
        partes.append(f"{len(sl)} lección(es) repetida(s) para Shift Left ({', '.join(x['id'] for x in sl)})")
    if not partes:
        return ""
    return "foreman: " + " · ".join(partes) + "."


def autoprueba():
    fallos = []
    with tempfile.TemporaryDirectory() as tmp:
        reg = Path(tmp) / ".foreman"
        reg.mkdir()
        proj = Path(tmp) / "MiProyecto"
        proj.mkdir()
        (reg / "IDEAS.md").write_text(
            "| Fecha | Área | Idea | Por qué importa | Estado |\n"
            "|---|---|---|---|---|\n"
            "| 2026-12-01 | kiln | idea A | test | propuesta |\n"
            "| 2026-12-01 | reel | idea B | test | pendiente |\n"
            "| 2026-12-01 | fin | idea C | test | aprobada en backlog (2026-12-04) |\n"
            "| 2026-12-01 | kiln | idea D | test | aplicada (2026-12-02) |\n",
            encoding="utf-8",
        )
        (reg / "AUTOMATIZACIONES.md").write_text(
            "| Fecha | Automatización | Escalón | Tarea | Predicción (fechada) | Lentes | Medición |\n"
            "|---|---|---|---|---|---|---|\n"
            "| 2026-11-01 | bot | 7 rutina | algo | 2026-11-15 | vago | pendiente |\n",
            encoding="utf-8",
        )
        (reg / "DELEGACIONES.md").write_text(
            "| Fecha | Proyecto | Oficio | Equipo | Para qué | Comprobación | Costo (est. / real / cuota %) | ¿Se usó? | Qué faltó |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            "| 2026-12-11 | MiProyecto | quarry | flash | test | | ~10k | | |\n",
            encoding="utf-8",
        )
        (reg / "ambiente.md").write_text(
            f"- Proyectos (nombre → carpeta):\n  - OkProj → {proj}\n  - Ghost → {Path(tmp) / 'NoExiste'}\n",
            encoding="utf-8",
        )
        (reg / "LECCIONES.json").write_text(
            json.dumps([
                {
                    "id": "una-vez",
                    "estado": "activa",
                    "duena": "assay",
                    "leccion": "No debe disparar",
                    "historia": [{"fecha": "2026-12-20", "resultado": "repitio"}],
                },
                {
                    "id": "dos-veces",
                    "estado": "activa",
                    "duena": "foreman",
                    "leccion": "Sí debe disparar",
                    "historia": [
                        {"fecha": "2026-12-20", "resultado": "repitio"},
                        {"fecha": "2026-12-21", "resultado": "repitio"},
                    ],
                },
            ], ensure_ascii=False),
            encoding="utf-8",
        )
        d = relevar(reg, proyecto=proj, hoy=date(2026, 12, 11))
        if d["ideas_activas"] != 2:
            fallos.append(f"ideas_activas={d['ideas_activas']} != 2")
        if d["ideas_backlog"] != 1:
            fallos.append(f"ideas_backlog={d['ideas_backlog']} != 1")
        if len(d["vencidas"]) != 1:
            fallos.append(f"vencidas={len(d['vencidas'])} != 1")
        if d["delegaciones"]["hoy_incompletas"] != 1:
            fallos.append(f"hoy_incompletas={d['delegaciones']['hoy_incompletas']} != 1")
        if d["proyectos_rotos"] != ["Ghost"]:
            fallos.append(f"proyectos_rotos={d['proyectos_rotos']}")
        sl_ids = [x["id"] for x in d["shift_left_candidatas"]]
        if sl_ids != ["dos-veces"]:
            fallos.append(f"shift_left_candidatas={sl_ids} != ['dos-veces']")
        if "dos-veces" not in mensaje_corto(d):
            fallos.append("mensaje_corto no incluyó shift_left_candidatas")
        if not mensaje_corto(d):
            fallos.append("mensaje_corto vacío")
        (proj / "ESTADO.md").write_text("# Estado\n\n## Tramos\n- 2026-12-11 · ok · nada\n", encoding="utf-8")
        d2 = relevar(reg, proyecto=proj, hoy=date(2026, 12, 11))
        if not (d2["proyecto"] and d2["proyecto"]["tramo_hoy"]):
            fallos.append("no detectó tramo_hoy tras escribir ESTADO.md")
    if fallos:
        print("AUTOPRUEBA pulso.py FALLÓ:\n - " + "\n - ".join(fallos))
        return 1
    print("AUTOPRUEBA pulso.py OK")
    return 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Pulso determinista de foreman.")
    p.add_argument("--registros", default=str(Path.home() / ".foreman"))
    p.add_argument("--proyecto", default=None)
    p.add_argument("--hoy", default=None)
    p.add_argument("--resumen", action="store_true")
    p.add_argument("--hook-antigravity", action="store_true")
    p.add_argument("--hook-claude", action="store_true")
    p.add_argument("--cierre", action="store_true")
    p.add_argument("--estricto", action="store_true")
    p.add_argument("--autoprueba", action="store_true")
    args = p.parse_args(argv)

    if args.autoprueba:
        return autoprueba()

    hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    d = relevar(args.registros, args.proyecto, hoy)

    if args.hook_antigravity:
        msg = mensaje_corto(d)
        payload = {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]} if msg else {}
        print(json.dumps(payload, ensure_ascii=False))
        return 0

    if args.hook_claude:
        msg = mensaje_corto(d)
        if msg:
            print(msg)
        return 0

    # --resumen o --cierre
    problemas_cierre = []
    if args.cierre:
        if d["proyecto"] is None:
            problemas_cierre.append("falta --proyecto para validar ESTADO.md al cierre")
        else:
            if not d["proyecto"]["existe"]:
                problemas_cierre.append("no existe ESTADO.md en el proyecto")
            elif not d["proyecto"]["tramo_hoy"]:
                problemas_cierre.append(f"ESTADO.md no tiene un tramo fechado hoy ({d['hoy']})")
        if d["delegaciones"]["hoy_incompletas"]:
            problemas_cierre.append(f"{d['delegaciones']['hoy_incompletas']} delegaciones de hoy sin Comprobación/Costo/¿Se usó?")

    print(json.dumps({"pulso": d, "cierre_fallos": problemas_cierre}, ensure_ascii=False, indent=2))
    if args.estricto and problemas_cierre:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
