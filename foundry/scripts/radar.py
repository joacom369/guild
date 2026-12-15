"""Radar Continuo de frontera (foundry escalón 3): consulta feeds primarios curados sin editar skills.

Soporta feeds RSS/Atom y documentos/changelogs comparados por hash SHA-256 normalizado.
Nunca modifica SKILL.md ni IDEAS.md por su cuenta: emite un reporte para triage humano.

Uso:
    python foundry/scripts/radar.py --autoprueba
    python foundry/scripts/radar.py --solo-area 3 --limite-por-feed 3 --salida radar.md
"""
import argparse
import hashlib
import json
import re
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

FEEDS = [
    # Área 1 · Finanzas Cuantitativas y Cuántica
    {"id": "arxiv-qfin", "area": "1", "nombre": "arXiv q-fin", "tipo": "rss_atom", "url": "https://rss.arxiv.org/rss/q-fin"},
    {"id": "arxiv-quantph", "area": "1", "nombre": "arXiv quant-ph", "tipo": "rss_atom", "url": "https://rss.arxiv.org/rss/quant-ph"},
    {"id": "nber", "area": "1", "nombre": "NBER Working Papers", "tipo": "nber_json", "url": "https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search?page=1&perPage=10"},
    {"id": "skfolio", "area": "1", "nombre": "skfolio releases", "tipo": "rss_atom", "url": "https://github.com/skfolio/skfolio/releases.atom"},
    {"id": "pennylane", "area": "1", "nombre": "PennyLane releases", "tipo": "rss_atom", "url": "https://github.com/PennyLaneAI/pennylane/releases.atom"},
    # Área 2 · Econometría, Causalidad y ML Cuantitativo
    {"id": "arxiv-econem", "area": "2", "nombre": "arXiv econ.EM", "tipo": "rss_atom", "url": "https://rss.arxiv.org/rss/econ.EM"},
    {"id": "arxiv-cslg", "area": "2", "nombre": "arXiv cs.LG", "tipo": "rss_atom", "url": "https://rss.arxiv.org/rss/cs.LG"},
    {"id": "spreg", "area": "2", "nombre": "PySAL spreg releases", "tipo": "rss_atom", "url": "https://github.com/pysal/spreg/releases.atom"},
    {"id": "pymc", "area": "2", "nombre": "PyMC releases", "tipo": "rss_atom", "url": "https://github.com/pymc-devs/pymc/releases.atom"},
    {"id": "duckdb-news", "area": "2", "nombre": "DuckDB News", "tipo": "hash_doc", "url": "https://duckdb.org/news/"},
    # Área 3 · Agentes, Harness y Economía Multi-IA
    {"id": "claude-code-llms", "area": "3", "nombre": "Claude Code llms.txt", "tipo": "hash_doc", "url": "https://code.claude.com/docs/llms.txt"},
    {"id": "antigravity-llms", "area": "3", "nombre": "Antigravity llms.txt", "tipo": "hash_doc", "url": "https://antigravity.google/llms.txt"},
    {"id": "codex-changelog", "area": "3", "nombre": "OpenAI Codex changelog", "tipo": "hash_doc", "url": "https://developers.openai.com/codex/changelog"},
    {"id": "mcp-llms", "area": "3", "nombre": "MCP llms.txt", "tipo": "hash_doc", "url": "https://modelcontextprotocol.io/llms.txt"},
    {"id": "cf-agents-llms", "area": "3", "nombre": "Cloudflare Agents llms.txt", "tipo": "hash_doc", "url": "https://developers.cloudflare.com/agents/llms.txt"},
    # Área 4 · UI Editorial, DataViz / Geo y Media Programática
    {"id": "webdev-blog", "area": "4", "nombre": "web.dev Blog", "tipo": "hash_doc", "url": "https://web.dev/blog"},
    {"id": "maplibre-news", "area": "4", "nombre": "MapLibre News", "tipo": "hash_doc", "url": "https://maplibre.org/news/"},
    {"id": "remotion-blog", "area": "4", "nombre": "Remotion Blog", "tipo": "hash_doc", "url": "https://www.remotion.dev/blog"},
]

USER_AGENT = "guild-radar/1.0 (+https://github.com/joacom369/guild)"


def _texto_limpio(valor):
    return re.sub(r"\s+", " ", (valor or "")).strip()


def _tag_local(tag):
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parsear_rss_atom(crudo_bytes, limite=5):
    """Extrae entradas normalizadas de XML RSS 2.0, RSS 1.0 (RDF) o Atom."""
    root = ET.fromstring(crudo_bytes)
    items = []
    for elem in root.iter():
        nombre_tag = _tag_local(elem.tag)
        if nombre_tag not in {"item", "entry"}:
            continue
        titulo = ""
        enlace = ""
        ident = ""
        fecha = ""
        for hijo in elem:
            t = _tag_local(hijo.tag)
            if t == "title" and not titulo:
                titulo = _texto_limpio("".join(hijo.itertext()))
            elif t == "link":
                href = hijo.attrib.get("href", "").strip()
                txt = _texto_limpio("".join(hijo.itertext()))
                if href and not enlace:
                    enlace = href
                elif txt and not enlace:
                    enlace = txt
            elif t in {"id", "guid"} and not ident:
                ident = _texto_limpio("".join(hijo.itertext()))
            elif t in {"published", "updated", "pubDate", "date"} and not fecha:
                fecha = _texto_limpio("".join(hijo.itertext()))
        clave = ident or enlace or titulo
        if clave:
            items.append({"id": clave, "titulo": titulo or "(sin título)", "enlace": enlace, "fecha": fecha})
    return items[:limite]


def parsear_nber_json(crudo_bytes, limite=5):
    """Extrae working papers normalizados desde la API JSON pública de NBER."""
    datos = json.loads(crudo_bytes.decode("utf-8"))
    items = []
    for row in datos.get("results", []):
        rel_url = (row.get("url") or "").strip()
        enlace = f"https://www.nber.org{rel_url}" if rel_url.startswith("/") else rel_url
        titulo = _texto_limpio(row.get("title") or "")
        ident = _texto_limpio(row.get("id") or "") or enlace or titulo
        fecha = _texto_limpio(row.get("displaydate") or "")
        if ident:
            items.append({"id": ident, "titulo": titulo or "(sin título)", "enlace": enlace, "fecha": fecha})
    return items[:limite]


def hash_documento(crudo_bytes):
    """Normaliza saltos/espacios en texto para detectar cambios reales sin ruido de CRLF."""
    texto = crudo_bytes.decode("utf-8", errors="replace")
    normalizado = re.sub(r"\s+", " ", texto).strip()
    return hashlib.sha256(normalizado.encode("utf-8")).hexdigest()


def descargar_url(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def cargar_cache(ruta_cache):
    if ruta_cache and ruta_cache.exists():
        return json.loads(ruta_cache.read_text(encoding="utf-8"))
    return {"feeds": {}}


def guardar_cache(ruta_cache, datos):
    ruta_cache.parent.mkdir(parents=True, exist_ok=True)
    ruta_cache.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def correr_radar(feeds, cache, fetcher=descargar_url, limite_por_feed=3, timeout=15):
    """Ejecuta una pasada sobre los feeds y devuelve (novedades, errores, nuevo_cache)."""
    novedades = []
    errores = []
    feeds_cache = dict(cache.get("feeds", {}))
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for f in feeds:
        fid = f["id"]
        estado_previo = dict(feeds_cache.get(fid, {}))
        try:
            crudo = fetcher(f["url"], timeout=timeout)
            if f["tipo"] in {"rss_atom", "nber_json"}:
                vistos = list(estado_previo.get("vistos", []))
                vistos_set = set(vistos)
                parser = parsear_nber_json if f["tipo"] == "nber_json" else parsear_rss_atom
                entradas = parser(crudo, limite=max(limite_por_feed, 10))
                nuevas = [e for e in entradas if e["id"] not in vistos_set][:limite_por_feed]
                for e in nuevas:
                    novedades.append({
                        "area": f["area"],
                        "feed": f["nombre"],
                        "tipo": f["tipo"],
                        "titulo": e["titulo"],
                        "enlace": e["enlace"] or f["url"],
                        "fecha": e["fecha"] or ahora,
                    })
                todos_ids = [e["id"] for e in entradas] + [x for x in vistos if x not in {e["id"] for e in entradas}]
                feeds_cache[fid] = {"vistos": todos_ids[:200], "ultima_corrida": ahora}
            else:
                digest = hash_documento(crudo)
                prev_hash = estado_previo.get("sha256")
                if prev_hash is None:
                    novedades.append({
                        "area": f["area"],
                        "feed": f["nombre"],
                        "tipo": "hash_doc_base",
                        "titulo": f"Línea base registrada ({digest[:12]})",
                        "enlace": f["url"],
                        "fecha": ahora,
                    })
                elif prev_hash != digest:
                    novedades.append({
                        "area": f["area"],
                        "feed": f["nombre"],
                        "tipo": "hash_doc_cambio",
                        "titulo": f"Documento actualizado ({prev_hash[:8]} -> {digest[:8]})",
                        "enlace": f["url"],
                        "fecha": ahora,
                    })
                feeds_cache[fid] = {"sha256": digest, "ultima_corrida": ahora}
        except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError, ValueError) as exc:
            errores.append({"id": fid, "nombre": f["nombre"], "url": f["url"], "error": str(exc)})

    return novedades, errores, {"ultima_corrida": ahora, "feeds": feeds_cache}


def formatear_markdown(novedades, errores, cantidad_feeds):
    lineas = [
        f"# Radar Continuo · {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        f"- Feeds consultados: {cantidad_feeds}",
        f"- Novedades detectadas: {len(novedades)}",
        f"- Feeds con error/timeout: {len(errores)}",
        "",
        "## Novedades para triage humano (máx. 5 min -> ~/.foreman/IDEAS.md)",
        "",
    ]
    if not novedades:
        lineas.append("Sin cambios respecto a la última corrida.")
    else:
        lineas.append("| Área | Fuente | Tipo | Título / Cambio | Enlace |")
        lineas.append("|---|---|---|---|---|")
        for n in novedades:
            t = n["titulo"].replace("|", "\\|")
            lineas.append(f"| {n['area']} | {n['feed']} | `{n['tipo']}` | {t} | {n['enlace']} |")
    if errores:
        lineas.extend(["", "## Feeds con error o timeout (no bloquea)", ""])
        for e in errores:
            lineas.append(f"- `{e['id']}` ({e['url']}): {e['error']}")
    return "\n".join(lineas) + "\n"


def autoprueba():
    rss_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel><title>Demo</title>
      <item><title>Paper A</title><link>https://example.org/a</link><guid>id-a</guid><pubDate>2026-12-14</pubDate></item>
      <item><title>Paper B</title><link>https://example.org/b</link><guid>id-b</guid><pubDate>2026-12-13</pubDate></item>
    </channel></rss>"""
    atom_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry><title>Release 2.0</title><id>rel-2</id><link href="https://example.org/r2"/><updated>2026-12-14</updated></entry>
    </feed>"""
    nber_json = json.dumps({
        "results": [
            {"id": "wp-1", "title": "Working Paper X", "url": "/papers/w99999", "displaydate": "December 2026"}
        ]
    }).encode("utf-8")
    estado_doc = {"body": b"# llms.txt\nv1\n"}

    def fake_fetch(url, timeout=15):
        if "rss" in url:
            return rss_xml
        if "atom" in url:
            return atom_xml
        if "nber" in url:
            return nber_json
        if "caido" in url:
            raise urllib.error.URLError("timeout simulado")
        return estado_doc["body"]

    feeds_test = [
        {"id": "f-rss", "area": "1", "nombre": "RSS", "tipo": "rss_atom", "url": "https://test/rss"},
        {"id": "f-atom", "area": "2", "nombre": "Atom", "tipo": "rss_atom", "url": "https://test/atom"},
        {"id": "f-nber", "area": "1", "nombre": "NBER", "tipo": "nber_json", "url": "https://test/nber"},
        {"id": "f-doc", "area": "3", "nombre": "Doc", "tipo": "hash_doc", "url": "https://test/llms.txt"},
        {"id": "f-fail", "area": "4", "nombre": "Caido", "tipo": "hash_doc", "url": "https://test/caido"},
    ]

    with tempfile.TemporaryDirectory() as tmp:
        ruta_cache = Path(tmp) / "radar_cache.json"
        cache0 = cargar_cache(ruta_cache)
        nov1, err1, cache1 = correr_radar(feeds_test, cache0, fetcher=fake_fetch, limite_por_feed=3)
        assert len(nov1) == 5, f"Esperaba 5 novedades en corrida 1 (2 rss + 1 atom + 1 nber + 1 base), obtuve {len(nov1)}"
        assert len(err1) == 1 and err1[0]["id"] == "f-fail"
        guardar_cache(ruta_cache, cache1)

        # Segunda pasada idéntica: 0 novedades
        cache_recargado = cargar_cache(ruta_cache)
        nov2, err2, _ = correr_radar(feeds_test, cache_recargado, fetcher=fake_fetch, limite_por_feed=3)
        assert len(nov2) == 0, f"Idempotencia rota: esperaba 0 novedades, obtuve {len(nov2)}"
        assert len(err2) == 1

        # Cambio real en hash_doc -> detecta exactamente 1 cambio
        estado_doc["body"] = b"# llms.txt\nv2 nueva capacidad\n"
        nov3, _, _ = correr_radar(feeds_test, cache_recargado, fetcher=fake_fetch, limite_por_feed=3)
        assert len(nov3) == 1 and nov3[0]["tipo"] == "hash_doc_cambio"

    print("AUTOPRUEBA radar.py OK")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Radar Continuo de feeds primarios (foundry)")
    parser.add_argument("--autoprueba", action="store_true", help="Corre pruebas offline deterministas")
    parser.add_argument("--cache", default=str(Path.home() / ".foreman" / "radar_cache.json"))
    parser.add_argument("--solo-area", choices=["1", "2", "3", "4", "todas"], default="todas")
    parser.add_argument("--limite-por-feed", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--salida", help="Ruta opcional para guardar reporte Markdown")
    parser.add_argument("--sin-guardar-cache", action="store_true")
    args = parser.parse_args()

    if args.autoprueba:
        return autoprueba()

    feeds_activos = [f for f in FEEDS if args.solo_area == "todas" or f["area"] == args.solo_area]
    ruta_cache = Path(args.cache)
    cache = cargar_cache(ruta_cache)
    novedades, errores, nuevo_cache = correr_radar(
        feeds_activos, cache, limite_por_feed=args.limite_por_feed, timeout=args.timeout
    )
    if not args.sin_guardar_cache:
        guardar_cache(ruta_cache, nuevo_cache)

    reporte = formatear_markdown(novedades, errores, len(feeds_activos))
    if args.salida:
        Path(args.salida).write_text(reporte, encoding="utf-8")
    print(reporte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
