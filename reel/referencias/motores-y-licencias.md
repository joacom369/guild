# Motores, licencias y ecosistema de `reel`

Relevado el **2026-11-29** (actualizado el **2026-12-14**). **Regla fija:** verificar la herramienta ya disponible en el proyecto antes de sumar dependencias, y pedir autorización explícita al usuario antes de instalar MCPs, paquetes globales o modelos AI.

## 1. Las cuatro capas programáticas

### Capa Motion (técnica de animación en web / DOM)

| Herramienta | Repo / Origen | Licencia y cuidado | Cuándo usarla |
|---|---|---|---|
| **GSAP** | `greensock/GSAP` | **Licencia estándar propia (no MIT)**: gratuita en uso normal, restringida en productos donde el usuario revende o recompone animaciones pago | Timelines complejas, *staggers* precisos, SVG *morph* en HTML/HyperFrames |
| **Motion** | `motiondivision/motion` | **MIT** | Resortes y animaciones de layout en React / Remotion o JS moderno |
| **anime.js** | `juliangarnier/anime` | **MIT** | Motor liviano en JS puro para líneas SVG y timelines sin React |
| **Theatre.js** | `theatre-js/theatre` | **Apache-2.0** (sigue en `v0.7.2` con 1.0 privada; **evitar para apuestas nuevas**) | Sólo mantener proyectos que ya lo usan |

### Capa 3D / 2.5D

| Herramienta | Repo / Origen | Licencia y cuidado | Cuándo usarla |
|---|---|---|---|
| **Blender MCP** | `ahujasid/mcp-for-blender` | **MIT** (Blender es GPL) | Armar sets 3D iluminados en Blender 4.2+, importar cut-outs 2D y renderizar pases CLI |
| **Three.js** | `mrdoob/three.js` | **MIT** | Escenas 3D deterministas por frame en navegador o WebGL |
| **React Three Fiber** | `pmndrs/react-three-fiber` | **MIT** | Integración declarativa de Three.js dentro de Remotion / React |
| **Babylon.js** | `BabylonJS/Babylon.js` | **Apache-2.0** | Escenas 3D completas o físicas en navegador cuando el proyecto ya usa Babylon |
| **Poly Haven** | polyhaven.com | **CC0** | HDRIs y texturas reales desgastadas sin costo de licencia |

### Capa AI Video (sólo con GPU local dedicada o nube autorizada)

| Herramienta | Repo / Origen | Licencia y cuidado | Cuándo usarla |
|---|---|---|---|
| **ComfyUI** | `Comfy-Org/ComfyUI` | **GPL-3.0** | Flujos por nodos reproducibles de imagen/video cuando hay GPU adecuada |
| **Wan 2.1** | `Wan-Video/Wan2.1` | **Apache-2.0** | Clips generativos abiertos desde prompt (pide VRAM alta) |
| **HunyuanVideo** | `Tencent-Hunyuan/HunyuanVideo` | Licencia comunitaria Tencent (revisar restricciones comerciales/territoriales) | Generación cinematográfica abierta con GPU pesada |
| **LTX-Video** | `Lightricks/LTX-Video` | Apache-2.0 / términos del modelo (verificar pesos antes de uso comercial) | Generación rápida de planos de prueba o *b-roll* sintético |

### Capa Render, audio y empaquetado

| Herramienta | Repo / Origen | Licencia y cuidado | Cuándo usarla |
|---|---|---|---|
| **Remotion** | `remotion-dev/remotion` | **Licencia propia** (gratuita para individuos y equipos de hasta 3 personas; comercial para empresas grandes; usar **Mediabunny** en lugar de `@remotion/webcodecs` deprecado rumbo a v5) | Demos SaaS/React, subtítulos palabra por palabra, composición final de capas (`npx remotion skills add` para guías en código) |
| **HyperFrames** | `heygen-com/hyperframes` | Revisar `LICENSE` vigente del repo al adoptar | Convertir composiciones HTML/CSS/GSAP directo a MP4 sin montar un proyecto React |
| **Motion Canvas** | `motion-canvas/motion-canvas` | **MIT** | Explicadores técnicos, algoritmos, flujos de código y diagramas en TypeScript (`yield*`) |
| **Manim** | `ManimCommunity/manim` | **MIT** (`v0.19+` usa `pyav` sin FFmpeg externo y se instala limpio vía `uv`) | Explicadores matemáticos, econometría y demostraciones visuales en Python |
| **OpenAI Whisper / faster-whisper** | `openai/whisper` · `SYSTRAN/faster-whisper` (`v1.2.1`) | **MIT** | Extraer timestamps palabra por palabra (`--word_timestamps True`; `faster-whisper` agrega Silero-VAD v6 y `distil-large-v3` en CPU/GPU) |
| **earshot** | `Leonxlnx/earshot` | Revisar repo/licencia al instalar | Generación y revisión de audio/efectos en CPU con cues exactos al frame |
| **FFmpeg / ffprobe** | `FFmpeg/FFmpeg` | **LGPL / GPL** | Extracción de referencia, hojas de contacto, unión de audio/video, recorte y encode H.264/MP4 final |

## 2. Skills externas y referencias de soporte (no se instalan por defecto)

Si un proyecto dedicado de video lo pide explícitamente (siempre consultando al usuario antes):
- `mcp-for-blender`: `uvx mcp-for-blender setup` / `uvx mcp-for-blender install-addon`
- `whisper`: `pip install -U openai-whisper`
- Skills de ecosistema (consultar bajo demanda sin dejar carga permanente en el gremio): `remotion-dev/skills`, `greensock/gsap-skills`, `LottieFiles/motion-design-skill`, `angrypenguinpng/blender-claymation-skill`.
