# Flujo 2.5D, motion por frames y protocolo de revisión

Plantillas concretas para trabajar sin improvisación desde la referencia hasta el MP4 verificado.

## 1. Descomposición de referencia (`REFERENCE.md`)

1. Extraer cuadros representativos:
   ```bash
   ffmpeg -i referencia.mp4 -vf "fps=2,scale=540:-2" frames/ref-%04d.jpg
   ```
2. Completar `REFERENCE.md` rotulando cada campo según su naturaleza:

| Campo | Valor | Estado | Nota |
|---|---|---|---|
| Resolución y relación | `1080×1920` (`9:16`) o `1920×1080` | `medido` | Confirmado con `ffprobe` |
| Tasa de cuadros | `30 fps` o `60 fps` | `medido` | Toda tabla de tomas trabaja sobre esta base |
| Duración total y beat de corte | ej. `55–70 s`, ~`2 s` por idea | `medido` / `estimado` | Cortar al aparecer idea nueva |
| Paleta e iluminación | ej. luz clave cálida lateral + práctico | `estimado` | Nunca usar gradientes genéricos de relleno |
| Reglas adoptadas | p. ej. 3–5 sets reutilizados | `decisión` | Lo propio del proyecto nuevo |

---

## 2. Contrato narrativo, `sources.md` y Shot List frame-exacta

- **Guion (`150–170` palabras para `~60 s`)**: gancho inicial claro, giro central alrededor del `65 %` del clip (ej. `40 s`), cierre conectado al inicio. Cada afirmación fáctica o número lleva su cita en `sources.md`.
- **Para demos de producto (`15–30 s`)**: estructurar cada escena en cinco marcas de tiempo verificables:
  `Reveal` (entra la interfaz) → `Press` (acción de cursor/tecla) → `Result` (respuesta real de pantalla) → `Hold` (pausa mínima de lectura de titular y resultado) → `Cut`.

Ejemplo de fila en tabla de tomas (`30 fps`):

| ID | Frames | Seg. | Locución / Texto | Set | Cámara | Elemento / Personaje | Prop | Sonido |
|---|---|---|---|---|---|---|---|---|
| `S07` | `1215–1290` | `2,5` | "Y la bola cayó..." | `Observatorio` | Plano medio lateral `35 mm` | Personaje gira vista (`thought → action`) | Jarra bronce | Clic metálico `f.1220` |

---

## 3. Reglas de escena 2.5D (Blender MCP)

1. **Tres pases con compuerta:**
   - `Pase 1 BLOCK`: volúmenes con medidas verosímiles, altura de cámara real y ritmo de cortes.
   - `Pase 2 LIGHT`: una luz clave motivada (ventana, lámpara, sol), prácticos cálidos secundarios y profundidad de campo suave. Prohibido iluminar plano sin dirección.
   - `Pase 3 DRESS`: materiales desgastados (CC0 Poly Haven) y detalle narrativo útil, sin ruido visual detrás del texto.
2. **Prop héroe:** antes de animarlo, aprobar un *turntable* de **6 ángulos** (`frente, 3/4, perfil, atrás, picado, detalle`).
3. **Personajes 2D *cut-out* dentro del set 3D:**
   - Dibujar partes separadas en SVG (cabeza, torso, brazos, piernas) y hojas de reemplazo (`eyes`: neutral / wide / narrow / closed / side-look; `mouth`: closed / small / wide / frown / grin; `extra`: sweat / blush).
   - Exportar PNG a `2×` con transparencia, importar como planos (*Images as Planes*), material `Emit`/`Shadeless` que no se quema con la luz 3D + sombra suave proyectada en el piso para que no flote.
   - **Actuación por beats:** `thought` → `anticipation` → `action` → `hold`. Prohibido el rebote ocioso constante o el *whoosh* automático en cada corte.

---

## 4. Subtítulos, renders parciales y revisión en 4 campos

- **Subtítulos palabra por palabra (`Whisper`):**
  ```bash
  whisper voz.wav --model small --word_timestamps True --output_format json --output_dir captions/
  ```
- **Re-render parcial de una escena fallida (Blender CLI):**
  ```bash
  blender -b episodio.blend -o //revision/fix_ -s 1215 -e 1290 -a
  ```
- **Contrato de crítica y corrección (`WHERE / PROBLEM / CHANGE / KEEP`):**
  Cada defecto visto en `contacto.png` o `celular_360.png` se formula antes de editar para no romper tomas ya aprobadas:
  - `WHERE`: rango exacto de frames o timestamp.
  - `PROBLEM`: defecto visible concreto (lectura en `360 px`, sombra faltante, corte abrupto, cifra sin fuente).
  - `CHANGE`: ajuste mínimo puntual.
  - `KEEP`: qué elementos del plano/toma **no** se tocan.
