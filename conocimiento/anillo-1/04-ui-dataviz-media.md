# Área 4 · UI Editorial, DataViz / Geo, QA Visual y Media Programática

Última actualización verificada: **2026-12-14**. El oficio general vive en `kiln`, `reel` y `hallmark`; acá están los estándares de vanguardia para interfaces cuantitativas, mapas y video programático.

## Stack y prácticas de frontera (2025–2026)

| Bloque | Herramienta / Fuente primaria (URL + fecha) | Qué aporta | Cuidado / límite |
|---|---|---|---|
| **DataViz financiera y editorial** | `Apache ECharts 6.0/6.1` (`2025-07` / `2026-05`, [changelog](https://echarts.apache.org/en/changelog.html)) · `Observable Plot 0.6.19` (`2026-11-05`, [releases](https://github.com/observablehq/plot/releases)) · `D3 7.9.2` (`2026-11`) | Tokens nativos, cambio dinámico dark/light, *axis breaks*, `matrix`, `display-p3` | Revisar migración menor de v5 a v6 en ECharts |
| **Mapas y 3D/WebGPU** | `MapLibre GL JS v5/v6` (`2026-07`, [newsletter](https://maplibre.org/news/2026-08-02-maplibre-newsletter-july-2026/)) · `deck.gl v9.4.0` (`2026-09-05`, [tag](https://github.com/visgl/deck.gl/releases/tag/v9.4.0)) | Globo, MLT, fallback de fuentes locales, picking 3D y soporte WebGPU | MapLibre v6 es ESM-only (sin WebGL1/UMD); filtrar WGSL si pesa el bundle de deck.gl |
| **Web Platform y Tokens** | `W3C Design Tokens 2025.10` (`2025-10-28`, [spec](https://www.designtokens.org/TR/2025.10/)) · **WebGPU + Scroll-Driven** (`2025-11` / `2026-10`, [web.dev](https://web.dev/blog/web-platform-10-2026)) | Tokens compartidos CSS/charts y scrollytelling CSS puro sin listeners JS | Mantener **WCAG 2.2 AA** (APCA sigue no normativo en WCAG 3.0 WD); fallback `IntersectionObserver` si hay navegadores viejos |
| **UI embebida en agentes** | `MCP Apps` (`io.modelcontextprotocol/ui`, `2026-01-26`, [blog](https://blog.modelcontextprotocol.io/mcp-apps-bringing-ui-capabilities-to-mcp-clients/)) | Recursos `ui://` sandboxed en clientes MCP con puente JSON-RPC | Mantener siempre fallback textual para clientes que no rendericen `ui://` |
| **QA semántico y accesibilidad** | `Playwright ARIA Snapshots` (`2026-01-30`, [release notes](https://playwright.dev/docs/release-notes)) · `axe-core 4.14.0` (`2026-10`, [releases](https://github.com/dequelabs/axe-core/releases)) | Complementan capturas de `foto_pagina.py` con árbol ARIA YAML legible y WCAG 2.2 AA | No reemplazan diff visual de layout/tipografía ni validan contraste sobre canvas WebGL |
| **Video programático (`reel`)** | `Remotion + Mediabunny` (`2025-09-01`, [blog](https://www.remotion.dev/blog/mediabunny)) · `Manim v0.19` (`2025-01`/`2025-12`, [releases](https://github.com/ManimCommunity/manim/releases)) · `Motion Canvas 3.17/3.18α` | Reemplaza `@remotion/webcodecs` (deprecado hacia v5); Manim usa `pyav` e instala vía `uv` | Evitar `Theatre.js` para proyectos nuevos (`0.7.2`, 1.0 privada) |
| **Subtítulos y 3D en `reel`** | `faster-whisper v1.2.1` (`2025-10-31`, [releases](https://github.com/SYSTRAN/faster-whisper/releases)) · `mcp-for-blender` ([repo](https://github.com/ahujasid/mcp-for-blender)) | Silero-VAD v6 + `distil-large-v3` para subtítulos exactos; set 3D vía `uv` | Vigilar bifurcaciones de `mcp-for-blender` al fijar versión |

## Feeds en Radar Continuo
- `https://web.dev/blog` · `https://blog.modelcontextprotocol.io/` · `https://maplibre.org/news/` · `https://www.remotion.dev/blog` · `https://playwright.dev/docs/release-notes`

## Referente interno destilado
- **«La Travesía» (`Portfolio`, PR #7 `40036f0`, `2026-12`):** recorrido continuo WebGL2/Three.js (`RoomEnvironment`, *instanced meshes*, shader procedural en `onBeforeCompile`) acoplado en vivo a demos reales + compilación *fail-fast* con manifiesto SHA-256 y verificación i18n estricta. Los 4 principios transferibles quedaron incorporados en [`kiln/referencias/narrativa-creativa.md`](../../kiln/referencias/narrativa-creativa.md) § 6.
