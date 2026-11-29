---
name: reel
description: >
  Oficio para producir video y motion programático en código MP4, demos de producto de 15 a 30 s, explicadores técnicos
  o de datos y escenas 2.5D/3D (personajes 2D cut-out en sets 3D iluminados). Cubre análisis frame a frame de referencia,
  guion con fuentes verificables, tabla de tomas exacta por frame, producción por pases en Blender MCP o motores web
  (Remotion, HyperFrames, Motion Canvas, Manim, GSAP, Theatre.js), subtítulos Whisper, audio CPU, hoja de contacto FFmpeg
  y bucle de revisión acotada. Usar cuando el usuario pide crear o editar un video, animación por código, lanzamiento
  audiovisual, reel, Short 2.5D o invoca /reel. No construye páginas web ni tableros (`kiln`), no analiza cifras (`assay`) ni
  controla el rigor de datos (`provenance`, `hallmark`).
argument-hint: "[qué video o animación se produce]"
license: MIT
---

# Reel

El carrete de taller para producir video programático, clips de lanzamiento y piezas 2.5D/3D con método verificable. No reemplaza a `kiln` (páginas y tableros DOM) ni a `assay`/`hallmark` (cálculo y verificación de cifras): cuando el entregable es un **MP4** o una secuencia animada por frames, `reel` manda en Fase 5.

## 0. Alcance y compañeras

| Situación | Skill compañera | Qué resuelve |
|---|---|---|
| Decidir si hace falta video o qué formato conviene | `compass` | Veredicto técnico y alcance |
| El guion cita cifras, hechos históricos o métricas de un análisis | `provenance` + `hallmark` | Todo dato en `sources.md`; ninguna cifra huérfana ni sin fuente |
| El clip es una demo de pantalla o app hecha en el taller | `kiln` | Pantallas limpias y tokens antes de animar por frame |
| Código de escena o compositor | `ponytail` | Mínima complejidad, cero dependencias no pedidas |

**Regla de instalaciones:** **nunca** instalar paquetes NPM/Python, servidores MCP ni pesos de modelos AI (ComfyUI, Wan, Hunyuan, LTX, Whisper) sin pedir confirmación previa al usuario.

---

## 1. Descomponer referencia y medir (`REFERENCE.md`)

Si el usuario trae un video de referencia o un estilo concreto, extraer cuadros antes de escribir guion o código:

```bash
ffmpeg -i referencia.mp4 -vf "fps=2,scale=540:-2" frames/ref-%04d.jpg
```

Volcar la anatomía en `REFERENCE.md` siguiendo las plantillas de [referencias/flujo-25d-y-prompts.md](referencias/flujo-25d-y-prompts.md), **rotulando cada parámetro** como `medido` (resolución, fps, segundos por toma), `estimado` (distancia focal, luz aproximada) o `decisión` (lo que se adopta o descarta).

- **Regla *clean-room*:** se estudia la gramática (ritmo, encuadre, iluminación, tipografía, densidad de subtítulos); nunca se clonan marcas, personajes ni guiones ajenos.

---

## 2. Elegir motor sin inflar el stack

Consultá [referencias/motores-y-licencias.md](referencias/motores-y-licencias.md) para elegir la familia mínima según el pedido:

| Objetivo | Motor principal | Apoyo / Render |
|---|---|---|
| Demo de producto web / lanzamiento (`15–30 s`) | `HyperFrames` (HTML → MP4) o `Remotion` (React → MP4) | `GSAP` / `Motion` / `anime.js` / `Theatre.js` + `FFmpeg` |
| Explicador técnico, matemático o de datos | `Motion Canvas` (TS) o `Manim` (Python) | `FFmpeg` |
| Short o escena 2.5D / 3D | `Blender 4.2+` vía `mcp-for-blender` (y Three.js / R3F / Babylon si va a WebGL) | Sets CC0 Poly Haven + `Whisper` + `Remotion` / `FFmpeg` |
| Generación AI de clips | `ComfyUI` + `Wan 2.1` / `HunyuanVideo` / `LTX-Video` | Sólo si hay GPU dedicada o nube aprobada |

Verificá primero qué ya está instalado en la máquina (`ffmpeg`, `ffprobe`, `blender`, `node`, `uv`) y presentá opciones al usuario antes de instalar nada nuevo.

---

## 3. Guion verificable (`sources.md`) y Shot List por frame

Antes de abrir el compositor o Blender:

1. **`sources.md`:** cada dato fáctico, fecha o cifra que entra al guion o a un subtítulo lleva fuente verificable. Ningún número inventado ni rango inflado para sonar mejor.
2. **Shot list frame-exacta (`30 fps` o `60 fps`):** tabla con columnas `id`, `frames [inicio–fin]`, `duración_s`, `locución / texto`, `set`, `cámara`, `elemento / personaje`, `prop`, `sonido`, `nota`.
   - En 2.5D: reutilizar **3 a 5 sets**; cortes alineados a cada idea nueva (~2 s por beat cuando el formato es vertical).
   - En motion UI / demos de producto: respetar ventanas mínimas de lectura (`Reveal → Press → Result → Hold → Cut`) para que el titular y el resultado puedan leerse sin apuro antes del corte.
3. **Voz, subtítulos y audio:** si hay locución real, generar timestamps palabra por palabra con `Whisper` (`--word_timestamps True`) y alinear subtítulos y efectos (p. ej. `earshot` en CPU) contra los números de frame exactos de la shot list.

---

## 4. Producción por pases con compuerta

No pasar de pase sin mirar un render rápido del anterior (el detalle completo y prompts están en [referencias/flujo-25d-y-prompts.md](referencias/flujo-25d-y-prompts.md)):

- **En Blender / 2.5D:**
  1. `Pase 1 BLOCK`: volúmenes gruesos, escala real, encuadres de cámara y pacing de cortes (`1080×1920` o relación pedida).
  2. `Pase 2 LIGHT`: una luz clave motivada + prácticos cálidos + profundidad de campo controlada.
  3. `Pase 3 DRESS`: materiales desgastados y assets CC0; props héroe aprobados con turntable de 6 ángulos; personajes 2D cut-out (`SVG → PNG 2×` con partes separadas y hojas de expresión `eyes / mouth / extra`), shader `Emit`/`Shadeless` con sombra de contacto en el piso y *acting beats* (`thought → anticipation → action → hold`, prohibido rebote ocioso constante).
- **En motion por código (`Remotion`, `HyperFrames`, `Motion Canvas`):**
  - Toda transformación nace determinísticamente del número de frame (`useCurrentFrame`, `interpolate`, `spring`, `yield*`) — **prohibido** usar `setTimeout`, `requestAnimationFrame` libre o relojes no reproducibles.
  - Respetar lo que está prohibido por defecto: gradientes vacíos de relleno, efectos sonoros de *whoosh* en cada corte sin motivo, cifras sin fuente o texto ilegible en celular (`360 px`).

---

## 5. Auditoría visual y bucle quirúrgico (`hoja_contacto.py`)

Nunca entregar un video sólo porque el render terminó sin error. Antes de mostrar al usuario, correr sobre el archivo final:

```bash
python scripts/hoja_contacto.py salida.mp4 revision/
```

El script verifica `ffprobe` (resolución, `fps`, duración, códecs, pista de audio en `probe.json`) y arma:
- `revision/contacto.png`: tira completa a `1 fps` (detección de saltos, cortes rotos, frames negros o pops).
- `revision/celular_360.png`: muestreo a `360 px` de ancho para comprobar lectura real de subtítulos y jerarquía visual en teléfono.

**Bucle de corrección acotada:** mirá **ambas** imágenes y redactá cada arreglo con cuatro campos obligatorios:

```text
WHERE:   frames 1215–1290 (escena 7)
PROBLEM: el subtítulo tapa la base del frasco y falta sombra de contacto
CHANGE:  subir subtítulo 140 px y bajar intensidad de luz de relleno en 30 %
KEEP:    encuadre lateral de cámara, curva del prop y entrada de audio en f. 1220
```

En escenas pesadas, re-renderizá primero sólo el rango tocado (p. ej. `blender -b episodio.blend -o //revision/fix_ -s 1215 -e 1290 -a`) antes del encode final en MP4.

**Cierre:** entregar el archivo/ruta final, el resumen de `probe.json`, las fuentes de `sources.md` (con acta de `hallmark` si afirma cifras de un análisis) y qué quedó sin probar (p. ej. reproducción en teléfono físico o audio en parlantes reales).
