#!/usr/bin/env python3
"""Auditor liviano de prosa e invariancia para `quill` (biblioteca estándar Python 3).

Uso:
    python quill/scripts/prosa.py <archivo> --idioma es|en [--registro paper|informe|poster|divulgacion] [--antes <original>] [--json] [--estricto]
    python quill/scripts/prosa.py --autoprueba

Lee .md, .txt, .tex (sin preámbulo/comentarios para prosa, conservando ecuaciones y citas para invariancia) y .docx.
Mide señales léxicas Tier 1/2, tics sintácticos/micro-estructurales, ritmo (burstiness), higiene tipográfica
e invariancia de cifras, ecuaciones, \\cite/\\ref y citas parentéticas respecto de --antes.

No juzga la verdad de los hechos ni reemplaza la lectura humana. Código de salida:
- 0 si no hay fallos (o en modo reporte sin --estricto)
- 1 si falla --autoprueba, hay violaciones de invariancia o marcas invisibles/Tier 1 bajo --estricto.
"""
import argparse
import json
import math
import re
import statistics
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# --- Patrones por idioma (regex compiladas, insensibles a mayúsculas) ---

TIER1_ES = [
    ("conector_formulaico", r"\bcabe (destacar|mencionar|señalar|resaltar) que\b"),
    ("conector_formulaico", r"\bes (importante|fundamental|clave|crucial|preciso) (destacar|señalar|mencionar|resaltar|recordar) que\b"),
    ("conector_formulaico", r"\bvale la pena (señalar|mencionar|destacar|detenerse)\b"),
    ("conector_formulaico", r"\ben (conclusión|resumen|definitiva)\s*[,:]"),
    ("conector_formulaico", r"\ba fin de cuentas\b"),
    ("conector_formulaico", r"\bhoy en día\b"),
    ("conector_formulaico", r"\ben la actualidad\s*,"),
    ("conector_formulaico", r"\ben un mundo cada vez más\b"),
    ("conector_formulaico", r"\ben la era digital actual\b"),
    ("conector_formulaico", r"\bcomo se puede (ver|observar|apreciar)\b"),
    ("conector_formulaico", r"\b(es evidente|resulta claro|sin lugar a dudas|no cabe duda de) que\b"),
    ("conector_formulaico", r"\ba la hora de\s+[a-záéíóúüñ]+(?:ar|er|ir)\b"),
    ("residuo_chat", r"\b(permíteme explicarte|adentrémonos en|veamos en detalle|del lado positivo|excelente pregunta|espero que esto te sirva)\b"),
    ("inflacion_significado", r"\bmarcó un antes y un después\b|\bpiedra angular\b|\bcambio de paradigma\b|\bsin precedentes\b"),
]

TIER2_ES = [
    ("lexico_ia", r"\bholístic[oa]s?\b"),
    ("lexico_ia", r"\bdisruptiv[oa]s?\b"),
    ("lexico_ia", r"\btransformador(a|es|as)?\b"),
    ("lexico_ia", r"\bpanorama\b"),
    ("lexico_ia", r"\bentramado\b|\btapiz\b"),
    ("lexico_ia", r"\bcrucial(es)?\b|\bpivotal(es)?\b|\bvital(es)?\b"),
    ("lexico_ia", r"\bsubray(a|an|ando|ar|ó)\b|\bresalt(a|an|ando|ar|ó)\b|\bpone[nr]? de relieve\b"),
    ("lexico_ia", r"\bfoment(a|an|ando|ar|ó)\b|\bcataliz(a|an|ar|ador)\b"),
    ("lexico_ia", r"\bmultifacétic[oa]s?\b|\bintrincad[oa]s?\b"),
    ("lexico_ia", r"\binvaluable\b"),
    ("lexico_ia", r"\bdesentrañ(a|an|ar)\b|\bprofundiz(a|an|ar)\b"),
    ("lexico_ia", r"\brobust[oa]s?\b"),
    ("neutro_burocratico", r"\b(es menester|coadyuv[a-záéíóú]+|a efectos de|deviene en)\b"),
    ("copula_evadida", r"\b(se erige[n]? como|sirve[n]? como|actúa[n]? como|constituye[n]? un testimonio)\b"),
    ("falsa_agencia", r"\b(los datos (nos )?(cuentan|dicen|hablan)|el mercado premia|la historia juzga)\b"),
    ("metanarracion", r"\b(en la siguiente sección (exploraremos|veremos|analizaremos)|a continuación se detalla lo siguiente)\b"),
]

PARALLEL_ES = [
    r"\bno (es |se trata )?(solo|sólo|solamente|meramente)\b[^.;\n]{1,90}\bsino\b",
]

GERUND_TAIL_ES = r"(?:,|—|;)\s*(logrando|generando|permitiendo|provocando|produciendo|consolidando|fortaleciendo|evidenciando|reflejando|destacando|impulsando|alcanzando|creando|ofreciendo|brindando|marcando|subrayando|asegurando|fomentando|mostrando)\b"

TIER1_EN = [
    ("opener_formulaico", r"\bin recent (years|decades)\b"),
    ("opener_formulaico", r"\bwith the (rapid|fast|continuous|ongoing|explosive) (development|growth|rise|advancement|evolution) of\b"),
    ("opener_formulaico", r"\bdespite recent advances\b"),
    ("opener_formulaico", r"\bin today'?s\b|\bin the (era|age) of\b|\bever[- ](evolving|changing|growing)\b"),
    ("enfasis_anunciado", r"\bit is (worth|important) (noting|mentioning|to note|to mention|to emphasize|to highlight)\b"),
    ("enfasis_anunciado", r"\bit should be (noted|emphasized|pointed out|mentioned|stressed)\b"),
    ("enfasis_anunciado", r"\bneedless to say\b|\bhere'?s the thing\b|\bhere'?s why\b|\blet that sink in\b|\bmake no mistake\b"),
    ("enfasis_anunciado", r"(?:^|[.!?]\s+)(importantly|interestingly|notably|surprisingly|clearly|obviously|undoubtedly),"),
    ("inflacion_significado", r"\bpav(e|es|ed|ing) the way\b|\bshed(s|ding)? (new )?light on\b|\bbridge(s|d|ing)? the gap\b|\bof paramount importance\b|\bgame[- ]chang(er|ing)\b|\bgroundbreaking\b|\btransformative\b|\bparadigm shift\b"),
    ("residuo_chat", r"\b(great question!|i hope this helps|let me delve|here is a summary|certainly!)\b"),
    ("falsa_modestia", r"\b(this simple attempt|our modest contribution|we humbly|could potentially suggest|might possibly|might arguably)\b"),
    ("metanarracion", r"\b(the remainder of this paper is organized as follows|we now turn to|let me walk you through|this section delves into)\b"),
]

TIER2_EN = [
    ("lexico_ia", r"\bdelv(e|es|ed|ing)\b"),
    ("lexico_ia", r"\btapestry\b|\brealms?\b|\btestament\b|\bbeacon\b|\bcornerstones?\b|\bblueprint\b|\bsilver bullet\b"),
    ("lexico_ia", r"\bunderscor(e|es|ed|ing)\b|\bshowcas(e|es|ed|ing)\b"),
    ("lexico_ia", r"\bpivotal\b|\bparamount\b|\bcrucial(ly)?\b|\bvital\b|\binvaluable\b|\bvibrant\b"),
    ("lexico_ia", r"\bfoster(s|ed|ing)?\b|\bharness(es|ed|ing)?\b|\bleverag(e|es|ed|ing)\b|\bstreamlin(e|es|ed|ing)\b"),
    ("lexico_ia", r"\bintricat(e|ely)\b|\bmultifaceted\b|\bnuanced\b|\bholistic(ally)?\b|\bmeticulous(ly)?\b"),
    ("lexico_ia", r"\bseamless(ly)?\b|\bcutting[- ]edge\b|\bunprecedented\b|\bmyriad\b|\bplethora\b|\binterplay\b"),
    ("lexico_ia", r"\blandscapes?\b|\becosystems?\b|\bcomprehensive\b|\bextensive (experiments|analysis|simulations)\b|\brobust\b"),
    ("copula_evadida", r"\b(serves? as|stands? as|boasts)\s+(a|an|the)\b"),
    ("vague_attribution", r"\b(experts say|industry reports show|many observers note|some critics argue)\b"),
    ("work_log", r"\b(sanity check|verification layer|certification protocol|safeguard mechanism|trust framework|guardrail)\b"),
    ("falsa_agencia", r"\b(the data tells us|the complaint becomes|the decision emerges|the market rewards)\b"),
    ("adverbio_hueco", r"\b(genuinely|literally|honestly|fundamentally|inherently|inevitably)\b"),
]

PARALLEL_EN = [
    r"\bnot (just|only|merely|simply)\b[^.;\n]{1,80}\bbut\b",
    r"\b(is not|isn't|was not|wasn't)\b[^.;\n]{1,60}[,;—–:]\s*(it is|it's|it was|this is)\b",
]

ING_TAIL_EN = r"(?:,|—|;)\s*(highlighting|underscoring|showcasing|emphasizing|symbolizing|reflecting|signaling|signalling|paving|cementing|fostering)\b"

INVISIBLE_CHARS = {
    "\u200b": "ZWSP",
    "\u200c": "ZWNJ",
    "\u200d": "ZWJ",
    "\u2060": "WORD_JOINER",
    "\ufeff": "BOM",
}

CYRILLIC_HOMOGLYPHS = set("аеіорсхуАЕІОРСХУ")

NON_PROSE_TEX_ENVS = (
    "tabular", "tabularx", "longtable", "table", "figure", "equation",
    "align", "gather", "multline", "tikzpicture", "titlepage",
    "thebibliography", "verbatim", "lstlisting", "minted",
)


def read_raw(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        paras = []
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        for p in root.iter(f"{W_NS}p"):
            txt = "".join(t.text for t in p.iter(f"{W_NS}t") if t.text)
            if txt.strip():
                paras.append(txt)
        return "\n".join(paras)
    return path.read_text(encoding="utf-8", errors="replace")


def strip_tex_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in text.splitlines())


def extract_prose(raw: str, ext: str):
    """Devuelve texto limpio preservando aproximación de números de línea."""
    text = raw
    line_offset = 0

    if ext == ".tex":
        m = re.search(r"\\begin\{document\}", text)
        if m:
            line_offset = text[:m.end()].count("\n")
            text = text[m.end():]
        text = strip_tex_comments(text)
        # Reemplazar entornos no prosa conservando saltos de línea
        for env in NON_PROSE_TEX_ENVS:
            def _repl(match):
                return "\n" * match.group(0).count("\n")
            text = re.sub(
                rf"\\begin\{{{re.escape(env)}\*?\}}.*?\\end\{{{re.escape(env)}\*?\}}",
                _repl, text, flags=re.S,
            )
        # Quitar matemática en línea para no contaminar largo de oración / triadas
        text = re.sub(r"\$\$[^$]*\$\$", lambda m: " EQ " + ("\n" * m.group(0).count("\n")), text, flags=re.S)
        text = re.sub(r"\$[^$\n]+\$", " VAR ", text)
        text = re.sub(r"\\(label|ref|eqref|pageref|cite|citep|citet|includegraphics|input|include|vspace|hspace|setcounter|pagenumbering|addcontentsline|phantomsection)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", text)
        text = re.sub(r"\\(?:section|subsection|subsubsection|chapter|paragraph)\*?(?:\[[^\]]*\])?\{([^}]*)\}", r"\n\n", text)
        for _ in range(3):
            text = re.sub(r"\\(?:emph|textbf|textit|textrm|textsf|texttt|underline|footnote)\{([^{}]*)\}", r"\1", text)
        text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", text)
        text = text.replace("~", " ")
        # Convertir --- en raya real para detectarla como tic si aparece en prosa
        text = text.replace("---", "—")
    elif ext in {".md", ".markdown"}:
        # Quitar bloques de código cercados preservando saltos de línea
        text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
        text = re.sub(r"`[^`\n]+`", " CODE ", text)

    return text, line_offset


def find_pattern_hits(lines, line_offset, patterns, tier):
    hits = []
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        for cat, rx in patterns:
            for m in re.finditer(rx, line, flags=re.I):
                hits.append({
                    "tier": tier,
                    "categoria": cat,
                    "linea": idx + 1 + line_offset,
                    "fragmento": m.group(0).strip()[:100],
                })
    return hits


def find_bold_bullet_runs(lines, line_offset):
    runs = []
    cur = []
    for idx, line in enumerate(lines):
        if re.match(r"^\s*[-*•]\s+\*\*[^*\n]{1,60}:\*\*", line) or re.match(r"^\s*[-*•]\s+\*\*[^*\n]{1,60}\*\*:", line):
            cur.append(idx + 1 + line_offset)
        else:
            if len(cur) >= 3:
                runs.append({"inicio": cur[0], "fin": cur[-1], "cantidad": len(cur)})
            cur = []
    if len(cur) >= 3:
        runs.append({"inicio": cur[0], "fin": cur[-1], "cantidad": len(cur)})
    return runs


def split_sentences_for_rhythm(text: str):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    lens = []
    for p in paras:
        # Ignorar encabezados Markdown o listas cortas
        if p.startswith("#") or re.match(r"^[-*•]\s+", p):
            continue
        if len(p.split()) < 15:
            continue
        prot = re.sub(r"\b(p\. ej|ej|etc|vs|Sr|Sra|Dr|Dra|Lic|Prof|N°|art|cap|sec|fig|Tab|Eq|et al|i\.e|e\.g)\.", r"\1<DOT>", p, flags=re.I)
        prot = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", prot)
        for s in re.split(r"(?<=[.!?])\s+", prot):
            s = s.replace("<DOT>", ".").strip()
            w = len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", s))
            if w >= 4:
                lens.append(w)
    return lens


def find_metronome_runs(sent_lens):
    runs = []
    if len(sent_lens) < 4:
        return runs
    i = 0
    while i <= len(sent_lens) - 4:
        window = sent_lens[i:i + 4]
        if max(window) - min(window) <= 4 and min(window) >= 8:
            j = i + 4
            while j < len(sent_lens) and max(sent_lens[i:j + 1]) - min(sent_lens[i:j + 1]) <= 4:
                j += 1
            runs.append({"desde_oracion": i + 1, "hasta_oracion": j, "largos": sent_lens[i:j]})
            i = j
        else:
            i += 1
    return runs


def check_typography(raw: str, ext: str):
    # En Markdown/TXT quitamos bloques de código para no reportar código fuente
    sample = raw
    if ext in {".md", ".markdown"}:
        sample = re.sub(r"```.*?```", "", sample, flags=re.S)

    invisible = Counter()
    for ch, label in INVISIBLE_CHARS.items():
        c = sample.count(ch)
        if c:
            invisible[label] = c
    var_sel = len(re.findall(r"[\ufe00-\ufe0f\U000e0100-\U000e01ef]", sample))
    if var_sel:
        invisible["VARIATION_SELECTOR"] = var_sel

    # Homoglifos cirílicos pegados a letras latinas
    homoglyphs = []
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+[аеіорсхуАЕІОРСХУ]|[аеіорсхуАЕІОРСХУ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", sample):
        homoglyphs.append(m.group(0))

    nbsp = sample.count("\u00a0")
    # NBSP fuera de número+espacio+unidad/símbolo
    nbsp_anomalos = len(re.findall(r"(?<!\d)\u00a0|\u00a0(?![%°A-Za-z]{1,4}\b)", sample))

    quote_styles = []
    if re.search(r"[«»]", sample):
        quote_styles.append("espanolas")
    if re.search(r"[“”]", sample):
        quote_styles.append("curvas")
    if re.search(r'(?<!\\)"', sample):
        quote_styles.append("rectas")

    return {
        "invisibles": dict(invisible),
        "homoglifos": homoglyphs[:10],
        "nbsp_total": nbsp,
        "nbsp_anomalos": nbsp_anomalos,
        "estilos_comillas": quote_styles,
        "elipsis_unicode": sample.count("…"),
    }


def extract_invariants(raw: str, ext: str):
    text = strip_tex_comments(raw) if ext == ".tex" else raw
    # Evitar encabezados YAML o bloques de código en Markdown
    if ext in {".md", ".markdown"}:
        text = re.sub(r"```.*?```", "", text, flags=re.S)
    if ext == ".tex":
        m = re.search(r"\\begin\{document\}", text)
        if m:
            text = text[m.end():]

    # 1. Ecuaciones LaTeX
    eqs = Counter()
    for pat in [r"\$\$(.+?)\$\$", r"\\\[(.+?)\\\]", r"(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)"]:
        for m in re.finditer(pat, text, flags=re.S):
            norm = re.sub(r"\s+", "", m.group(1))
            eqs[norm] += 1

    # 2. Claves \cite, \citep, \citet, \ref, \eqref
    refs = Counter()
    for m in re.finditer(r"\\(cite|citep|citet|ref|eqref)\*?(?:\[[^\]]*\])?\{([^}]+)\}", text):
        kind = "cite" if m.group(1).startswith("cite") else "ref"
        for k in m.group(2).split(","):
            refs[f"{kind}:{k.strip()}"] += 1

    # 3. Citas parentéticas (Autor, YYYY) o (Autor y Autor, YYYY)
    pcites = Counter()
    for m in re.finditer(r"\(([A-ZÁÉÍÓÚÑ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ&\s.,-]{1,45},\s*(?:19|20)\d{2}[a-z]?)\)", text):
        norm = re.sub(r"\s+", " ", m.group(1)).strip()
        pcites[norm] += 1

    # 4. Números / porcentajes (normalizando ~\% y {,})
    cleaned = text.replace("~", " ").replace(r"\%", "%").replace("{,}", ",")
    # Quitar comandos \ref / \cite / labels antes de contar números para no duplicar claves
    cleaned_nums = re.sub(r"\\(cite|citep|citet|ref|eqref|label)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", cleaned)
    nums = Counter()
    for m in re.finditer(r"(?<![A-Za-z0-9\\])(-?\d+(?:[.,]\d+)*(?:\s?%)?)", cleaned_nums):
        val = re.sub(r"\s+", "", m.group(1))
        nums[val] += 1

    return {"numeros": nums, "ecuaciones": eqs, "refs_tex": refs, "citas_parenteticas": pcites}


def compare_invariants(before_inv, after_inv):
    diffs = {}
    has_issue = False
    for key in ("numeros", "ecuaciones", "refs_tex", "citas_parenteticas"):
        b, a = before_inv[key], after_inv[key]
        missing = dict(b - a)
        added = dict(a - b)
        if missing or added:
            has_issue = True
        diffs[key] = {"faltan": missing, "nuevos": added}
    return has_issue, diffs


def analyze_file(path: Path, idioma: str, registro: str, antes: Path = None):
    raw = read_raw(path)
    ext = path.suffix.lower()
    prose, offset = extract_prose(raw, ext)
    lines = prose.splitlines()
    words = len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+", prose))
    k = max(words / 1000.0, 0.001)

    t1_pats = TIER1_ES if idioma == "es" else TIER1_EN
    t2_pats = TIER2_ES if idioma == "es" else TIER2_EN
    par_pats = PARALLEL_ES if idioma == "es" else PARALLEL_EN
    tail_rx = GERUND_TAIL_ES if idioma == "es" else ING_TAIL_EN

    hits = []
    hits.extend(find_pattern_hits(lines, offset, t1_pats, "tier1"))
    hits.extend(find_pattern_hits(lines, offset, t2_pats, "tier2"))

    # Paralelismos negativos y colas gerundio/-ing
    par_hits = []
    for idx, line in enumerate(lines):
        for rx in par_pats:
            for m in re.finditer(rx, line, flags=re.I):
                par_hits.append({"linea": idx + 1 + offset, "fragmento": m.group(0).strip()[:120]})

    tail_hits = []
    for idx, line in enumerate(lines):
        for m in re.finditer(tail_rx, line, flags=re.I):
            tail_hits.append({"linea": idx + 1 + offset, "fragmento": m.group(0).strip()[:80]})

    # Rayas (em-dash)
    em_dashes = prose.count("—")
    em_dash_rate = round(em_dashes / k, 2)

    # Listas con negrita repetitiva
    bold_runs = find_bold_bullet_runs(lines, offset)

    # Tríadas sospechosas (heurística informativa, no bloqueante)
    if idioma == "es":
        triad_rx = r"\b[a-záéíóúüñ]{4,},\s+[a-záéíóúüñ]{4,}\s+y\s+[a-záéíóúüñ]{4,}\b"
    else:
        triad_rx = r"\b[a-z]{4,},\s+[a-z]{4,},?\s+and\s+[a-z]{4,}\b"
    triads = re.findall(triad_rx, prose, flags=re.I)

    # Ritmo / burstiness
    sent_lens = split_sentences_for_rhythm(prose)
    if sent_lens:
        mean_l = statistics.mean(sent_lens)
        sd_l = statistics.stdev(sent_lens) if len(sent_lens) > 1 else 0.0
        cv_l = sd_l / mean_l if mean_l else 0.0
        med_l = statistics.median(sent_lens)
    else:
        mean_l = sd_l = cv_l = med_l = 0.0
    metronome = find_metronome_runs(sent_lens)

    # Higiene tipográfica
    typo = check_typography(raw, ext)

    # Invariancia si se pasó --antes
    invariancia = None
    inv_fail = False
    if antes is not None:
        raw_antes = read_raw(antes)
        inv_antes = extract_invariants(raw_antes, antes.suffix.lower())
        inv_despues = extract_invariants(raw, ext)
        inv_fail, diffs = compare_invariants(inv_antes, inv_despues)
        invariancia = {"ok": not inv_fail, "diferencias": diffs}

    return {
        "archivo": str(path),
        "idioma": idioma,
        "registro": registro,
        "palabras": words,
        "oraciones": len(sent_lens),
        "ritmo": {
            "mediana": round(med_l, 1),
            "media": round(mean_l, 1),
            "de": round(sd_l, 1),
            "cv": round(cv_l, 2),
            "rachas_metronomo": metronome,
        },
        "senales": {
            "tier1": [h for h in hits if h["tier"] == "tier1"],
            "tier2": [h for h in hits if h["tier"] == "tier2"],
            "paralelismos_negativos": par_hits,
            "colas_gerundio_ing": tail_hits,
            "rayas_em": em_dashes,
            "rayas_em_por_1000p": em_dash_rate,
            "rachas_listas_negrita": bold_runs,
            "triadas_candidatas": len(triads),
        },
        "tipografia": typo,
        "invariancia": invariancia,
        "inv_fail": inv_fail,
    }


def format_report(rep):
    s = rep["senales"]
    r = rep["ritmo"]
    t = rep["tipografia"]
    lines = [
        f"Quill · prosa.py — {rep['archivo']} ({rep['idioma']}, {rep['registro']})",
        f"Palabras: {rep['palabras']} | Oraciones: {rep['oraciones']} | Largo mediana={r['mediana']}, media={r['media']}, DE={r['de']}, CV={r['cv']}",
        "",
        "Señales:",
        f"  Tier 1 (retirar): {len(s['tier1'])}",
    ]
    for h in s["tier1"][:15]:
        lines.append(f"    L{h['linea']} [{h['categoria']}] «{h['fragmento']}»")
    if len(s["tier1"]) > 15:
        lines.append(f"    ... (+{len(s['tier1']) - 15} más)")

    lines.append(f"  Tier 2 (revisar): {len(s['tier2'])}")
    for h in s["tier2"][:15]:
        lines.append(f"    L{h['linea']} [{h['categoria']}] «{h['fragmento']}»")
    if len(s["tier2"]) > 15:
        lines.append(f"    ... (+{len(s['tier2']) - 15} más)")

    lines.append(f"  Paralelismos negativos: {len(s['paralelismos_negativos'])}")
    for h in s["paralelismos_negativos"][:10]:
        lines.append(f"    L{h['linea']} «{h['fragmento']}»")

    lines.append(f"  Colas gerundio / -ing tras coma: {len(s['colas_gerundio_ing'])}")
    for h in s["colas_gerundio_ing"][:10]:
        lines.append(f"    L{h['linea']} «{h['fragmento']}»")

    lines.append(f"  Rayas (— / ---): {s['rayas_em']} ({s['rayas_em_por_1000p']}/1000p)")
    lines.append(f"  Rachas de listas **Etiqueta:** (>=3): {len(s['rachas_listas_negrita'])}")
    for run in s["rachas_listas_negrita"]:
        lines.append(f"    L{run['inicio']}-L{run['fin']} ({run['cantidad']} ítems)")
    lines.append(f"  Tríadas candidatas (aviso, no error): {s['triadas_candidatas']}")
    lines.append(f"  Rachas metrónomo (>=4 oraciones largo similar): {len(r['rachas_metronomo'])}")

    lines.append("")
    lines.append(
        f"Tipografía: invisibles={t['invisibles'] or 'ninguno'} | homoglifos={len(t['homoglifos'])} | "
        f"nbsp_anomalos={t['nbsp_anomalos']} | elipsis_unicode={t['elipsis_unicode']} | comillas={t['estilos_comillas']}"
    )

    if rep["invariancia"] is not None:
        inv = rep["invariancia"]
        estado = "OK (0 diferencias)" if inv["ok"] else "FALLO (hay diferencias)"
        lines.append("")
        lines.append(f"Invariancia vs --antes: {estado}")
        if not inv["ok"]:
            for key, d in inv["diferencias"].items():
                if d["faltan"] or d["nuevos"]:
                    lines.append(f"  {key}: faltan={d['faltan']} | nuevos={d['nuevos']}")

    return "\n".join(lines) + "\n"


def run_selftest():
    failures = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1. Borrador IA en ES
        es_ai = tmp / "ia_es.md"
        es_ai.write_text(
            "Cabe destacar que la integración vertical no solo busca reducir costos, sino también transformar el panorama —generando así un impacto crucial.\n\n"
            "En conclusión, el modelo sirve como un testimonio holístico y disruptivo.\u200b\n\n"
            "- **Velocidad:** Mejora rápida.\n"
            "- **Calidad:** Control continuo.\n"
            "- **Impacto:** Mayor retorno.\n",
            encoding="utf-8",
        )
        r_es = analyze_file(es_ai, "es", "informe")
        if len(r_es["senales"]["tier1"]) < 2:
            failures.append(f"ES IA: esperaba >=2 tier1, dio {len(r_es['senales']['tier1'])}")
        if len(r_es["senales"]["tier2"]) < 3:
            failures.append(f"ES IA: esperaba >=3 tier2, dio {len(r_es['senales']['tier2'])}")
        if not r_es["senales"]["paralelismos_negativos"]:
            failures.append("ES IA: no detectó paralelismo negativo")
        if not r_es["senales"]["colas_gerundio_ing"]:
            failures.append("ES IA: no detectó gerundio tras coma")
        if r_es["senales"]["rayas_em"] < 1:
            failures.append("ES IA: no detectó raya —")
        if len(r_es["senales"]["rachas_listas_negrita"]) != 1:
            failures.append("ES IA: no detectó racha de lista con negrita")
        if not r_es["tipografia"]["invisibles"]:
            failures.append("ES IA: no detectó carácter invisible ZWSP")

        # 2. Borrador IA en EN
        en_ai = tmp / "ia_en.md"
        en_ai.write_text(
            "In today's ever-evolving landscape, it is worth noting that our model serves as a pivotal breakthrough — not merely a tool, but a paradigm shift, underscoring the intricate interplay of rates.\n"
            "We delve into a comprehensive analysis to leverage this seamless approach.\n",
            encoding="utf-8",
        )
        r_en = analyze_file(en_ai, "en", "paper")
        if len(r_en["senales"]["tier1"]) < 3:
            failures.append(f"EN IA: esperaba >=3 tier1, dio {len(r_en['senales']['tier1'])}")
        if len(r_en["senales"]["tier2"]) < 4:
            failures.append(f"EN IA: esperaba >=4 tier2, dio {len(r_en['senales']['tier2'])}")
        if not r_en["senales"]["paralelismos_negativos"]:
            failures.append("EN IA: no detectó paralelismo negativo EN")
        if not r_en["senales"]["colas_gerundio_ing"]:
            failures.append("EN IA: no detectó cola -ing")

        # 3. Prosa humana limpia en ES
        es_clean = tmp / "limpio_es.md"
        es_clean.write_text(
            "El costo de depender del mercado no aparece en el precio: los proveedores ocasionales cobran lo mismo que el principal. "
            "Aparece en la cantidad (el centro de distribución deja de vender cerca del 9,5 % de lo que le piden) y, como indicio, en la calidad.\n\n"
            "Con los datos de 2025, la respuesta es que no. El VAN es negativo en los doce casos.\n",
            encoding="utf-8",
        )
        r_cl = analyze_file(es_clean, "es", "paper")
        if r_cl["senales"]["tier1"] or r_cl["senales"]["tier2"] or r_cl["senales"]["rayas_em"] or r_cl["tipografia"]["invisibles"]:
            failures.append(f"ES limpio dio falsos positivos: {r_cl['senales']} / {r_cl['tipografia']}")

        # 4. Invariancia (número alterado + cita borrada + ecuación alterada)
        orig = tmp / "orig.tex"
        orig.write_text(
            r"\begin{document}" + "\n"
            r"Según \cite{fama1993}, el retorno es 4,2\% con ecuación $r_t = \alpha + \beta m_t$ (Smith, 2020)." + "\n"
            r"\end{document}" + "\n",
            encoding="utf-8",
        )
        bad = tmp / "bad.tex"
        bad.write_text(
            r"\begin{document}" + "\n"
            r"El retorno es 4,5\% con ecuación $r_t = \beta m_t$." + "\n"
            r"\end{document}" + "\n",
            encoding="utf-8",
        )
        r_bad = analyze_file(bad, "es", "paper", antes=orig)
        if not r_bad["inv_fail"]:
            failures.append("Invariancia: no detectó alteración de número, cita y ecuación")
        diffs = r_bad["invariancia"]["diferencias"]
        if not diffs["numeros"]["faltan"] or not diffs["refs_tex"]["faltan"] or not diffs["ecuaciones"]["faltan"] or not diffs["citas_parenteticas"]["faltan"]:
            failures.append(f"Invariancia incompleta: {diffs}")

    if failures:
        print("AUTOPRUEBA FALLÓ:")
        for f in failures:
            print("  -", f)
        return 1
    print("AUTOPRUEBA OK: 4/4 bloques (IA ES, IA EN, limpio ES, invariancia) pasaron.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Auditor de prosa e invariancia para `quill`.")
    parser.add_argument("archivo", nargs="?", help="Archivo a analizar (.md, .txt, .tex, .docx)")
    parser.add_argument("--idioma", choices=["es", "en"], default="es")
    parser.add_argument("--registro", choices=["paper", "informe", "poster", "divulgacion"], default="informe")
    parser.add_argument("--antes", help="Archivo original para verificar invariancia de cifras, citas y ecuaciones")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    parser.add_argument("--estricto", action="store_true", help="Sale 1 si hay Tier 1, invisibles, homoglifos o invariancia rota")
    parser.add_argument("--autoprueba", action="store_true", help="Corre pruebas sembradas")
    args = parser.parse_args(argv)

    if args.autoprueba:
        sys.exit(run_selftest())
    if not args.archivo:
        parser.error("indicá <archivo> o --autoprueba")

    path = Path(args.archivo)
    if not path.is_file():
        sys.exit(f"No existe el archivo: {path}")
    antes = Path(args.antes) if args.antes else None
    if antes is not None and not antes.is_file():
        sys.exit(f"No existe --antes: {antes}")

    rep = analyze_file(path, args.idioma, args.registro, antes=antes)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_report(rep), end="")

    if rep["inv_fail"]:
        sys.exit(1)
    if args.estricto:
        if rep["senales"]["tier1"] or rep["tipografia"]["invisibles"] or rep["tipografia"]["homoglifos"]:
            sys.exit(1)


if __name__ == "__main__":
    main()
