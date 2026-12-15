# Adaptador: OpenAI Codex y Cursor (`AGENTS.md`)

**Estado (2026-12-14):** documentado, **pendiente de prueba en vivo** (manifiestos incluidos en el repositorio: [`AGENTS.md`](../AGENTS.md), [`.agents/skills.json`](../.agents/skills.json), [`.codex-plugin/plugin.json`](../.codex-plugin/plugin.json) y [`.cursor-plugin/plugin.json`](../.cursor-plugin/plugin.json)).

El núcleo no nombra a Codex ni a Cursor. Acá viven únicamente los mecanismos propios de ambas plataformas.

## Cómo resuelven el contrato

| Necesidad del núcleo | En Codex / Cursor | Estado |
|---|---|---|
| Saber qué oficio cargar y cuándo | `AGENTS.md` en raíz + carga por directorio/skill vía `.agents/skills.json` o manifiesto de plugin | documentado |
| Cargar un procedimiento a demanda | Leer `SKILL.md` y `referencias/` desde el plugin o carpeta del repo | documentado |
| Reglas que valen siempre | `AGENTS.md` (raíz y subcarpetas) + reglas de proyecto (`.cursor/rules/` en Cursor; `cli-config.json` en Codex) | documentado |
| Algo que pasa al abrir o editar | Hooks del proyecto (`.agents/hooks.json` o equivalente en Cursor) llamando a `pulso.py` / `guardia_secretos.py` | documentado |
| Agente con una tarea / equipos | Subagentes nativos y tareas en `worktree` aislado; revisión paralela con contraste (patrón *Bugbot* / *Auto-review*) | documentado |
| Correr solo, con horario | Automations en Codex o agentes en background / nube según plan | documentado |
| Conectores y UI | MCP estándar (incluidos clientes con `MCP Apps` `ui://`) + verificación de cuenta `quarry` | documentado |
| Pasos mecánicos | Los mismos scripts Python | documentado |

## Capacidades destacadas y economía multi-IA

- **Auto-review y pases paralelos:** usar pases paralelos de revisión con votación/contraste en cambios críticos o PRs complejos (criterio en [`tokenwise/referencias/economia-multi-ia.md`](../tokenwise/referencias/economia-multi-ia.md)).
- **Offloading local en Codex (`Ollama`):** mediante compatibilidad API OpenAI (`2026-01`), Codex puede ejecutar tareas mecánicas o pruebas sobre datos locales usando modelos en Ollama sin gastar cuota cloud (documentado).
- **Sandboxing:** mantener aprobación estricta o sandbox OS activado antes de correr comandos que escriben o salen a red.

## Checklist para marcar «probado»

- [ ] Instalar el plugin desde `.codex-plugin/plugin.json` o `.cursor-plugin/plugin.json` en un proyecto real y confirmar carga de `foreman` sin solapes.
- [ ] Verificar una ronda completa (`quarry` → `assay` → `hallmark`) y anotar consumo/resultado en `~/.foreman/DELEGACIONES.md`.
