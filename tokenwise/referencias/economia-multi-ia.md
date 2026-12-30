# Economía del conocimiento Multi-IA

Dueño único del protocolo: `tokenwise`. La implementación concreta de modelos, pools y límites de concurrencia vive en cada archivo de `adaptadores/`.

## 1. Principio: ventajas comparativas y competencia productiva

No se ata el trabajo a una única plataforma ni se asume que un modelo gana en todo. Como no existen benchmarks públicos reproducibles que comparen frente a frente plataformas completas (Antigravity vs. Claude Code vs. Codex) por tipo de nodo, la asignación arranca como **supuesto calibrable** y se ajusta con datos reales en `~/.foreman/DELEGACIONES.md`.

## 2. Matriz operativa por tipo de nodo (`supuesto calibrable`)

| Rol del nodo | Ventaja comparativa natural | Competencia productiva / alternativa |
|---|---|---|
| Orquestación, encuadre y método | Modelo planificador principal (`Orchestrator` / `Opus` / `Pro`) | En arquitectura o decisiones críticas: **2 propuestas independientes** (familia A vs. familia B) sintetizadas por `foreman` |
| Lectura masiva y extracción mecánica | Modelos rápidos/livianos (`Hydrogen Low/Med`, `flash`, `Sonnet`, `Haiku`) | Tareas repetitivas o con datos privados locales: **offloading local vía Ollama** a costo de cuota cloud 0 |
| Código multi-archivo o modelado | Ejecución en serie o `worktree` / `workspace: share` con tests automáticos | Si falla 2 veces en familia A → **rotar a familia B** en caliente (o revisor limpio) para romper visión túnel |
| Auditoría independiente (`hallmark` nivel 3) | **Familia distinta al productor** (si construyó Gemini → audita Claude; si construyó Claude → audita Gemini/Codex) | En rondas críticas: **2 revisores paralelos de familias distintas + contraste** (patrón votación *Bugbot*, `2026-01-15`) |
| Operación browser / DOM / UI vivo | Subagente `browser` liviano + `Playwright ARIA Snapshots` | Doble control: estructural (`axe-core` + ARIA) + inspección visual humana/capturas |

## 3. Cuándo activar competencia (*bake-off*) y cuándo NO

- **Activar competencia multi-familia o votación paralela sólo si:**
  1. se decide una arquitectura o un método de alto impacto;
  2. un bug o diagnóstico bloquea la ejecución tras 2 intentos en la misma familia;
  3. se cierra una ronda grande con auditoría independiente (`hallmark` nivel 3).
- **NO activar en tareas rutinarias:** usar **1 productor + control determinista** (`corrida.py`, `cifras.py`, tests). Poner dos modelos a competir por costumbre duplica cuota sin mejorar el piso.
- **Cegamiento doble en *bake-off* crítico:** cuando se lanzan 2 constructores independientes (familia A vs. familia B), no se ven entre sí y el revisor independiente recibe ambas salidas anonimizadas (`A`/`B`, sin nombre de modelo ni plan); para ediciones de skills usar `foundry/scripts/eval_skills.py ab`.

## 4. Subagentes aislados vs. Equipos paralelos (`Agent Teams` / `swarm`)

- **Subagente aislado (`invoke_subagent` / subagente efímero):** usar cuando los trabajadores son de **sólo lectura** o hacen partes independientes que **sólo reportan conclusiones/archivos al coordinador**. Mantiene contexto limpio y menor costo.
- **Equipo paralelo con tablero (`Agent Teams` / `swarm`):** usar cuando los trabajadores deben **coordinarse entre sí**, compartir estado o trabajar en copias de código paralelas (`worktree` / `workspace: share`). Nunca paralelizar sobre el mismo archivo sin aislamiento.

## 5. Cuidado de caché e offloading local (`Ollama`)

- **Cache-aware en loops:** dentro de un mismo loop largo con prefijo estable, evitar rotar de modelo turno por turno si eso invalida la caché de contexto (*prompt/KV cache*); escalar esfuerzo primero (`Low` → `Medium` → `High`) o cambiar de familia recién en cortes claros o bloqueos reales.
- **Offloading local:** cuando la plataforma admite endpoints locales compatibles (`Ollama` con API compatible Anthropic o OpenAI en `Claude Code` / `Codex`), derivar resúmenes mecánicos, clasificadores de bajo riesgo o pruebas sobre datos privados sin consumir cuota en la nube.
