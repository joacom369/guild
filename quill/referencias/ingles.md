# Guía de prosa natural en inglés (académico y financiero)

Referencia de `quill` para papers, *working papers*, tesis, *research notes*, *quant memos* y pósters en inglés. El estándar es la prosa directa y verificable de *Journal of Finance*, *BIS Quarterly Review*, notas de investigación de la Reserva Federal y *quant memos* institucionales.

> **Regla de dominio:** los términos técnicos definidos por el campo (*robust* en estadística robusta, *loss landscape* en optimización, *leverage* financiero, *navigation* en robótica, *heuristic* como clase de algoritmo) se conservan intactos.

---

## 1. Vocabulario y relleno a depurar (Tier 1 y Tier 2)

| Evitar (uso genérico / IA) | Preferir |
|---|---|
| `delve`, `explore`, `unpack` | examine, analyze, test, estimate |
| `tapestry`, `realm`, `landscape` (genérico), `ecosystem` (genérico) | field, market, sector, setting, sample |
| `underscore`, `highlight`, `showcase` (vague) | show, find, indicate, confirm |
| `pivotal`, `paramount`, `crucial`, `vital`, `invaluable` | state why it matters or drop the adjective |
| `foster`, `harness`, `leverage` (por *use*), `streamline` | use, apply, reduce, simplify, speed up |
| `intricate`, `multifaceted`, `nuanced`, `holistic`, `meticulous` | name the parts or assumptions explicitly |
| `testament`, `beacon`, `cornerstone`, `blueprint`, `roadmap`, `silver bullet` | describe the mechanism literally |
| `seamless`, `cutting-edge`, `ever-evolving`, `groundbreaking`, `game-changing`, `transformative` | report the measured change and benchmark |
| `serves as`, `stands as`, `boasts`, `features` (por *is/has*) | `is`, `are`, `has`, `contains` |
| `comprehensive / extensive experiments`, `a wide range of`, `numerous`, `substantial` (sin número) | give the exact count, sample, metric, and comparator |
| `novel` (más de 1 vez por sección), `to the best of our knowledge`, `for the first time` | keep at most one, only if literature search backs it |

---

## 2. Frases y estructuras típicas de IA en inglés académico

- **Aperturas formulaicas:** *In recent years, X has attracted increasing attention*; *With the rapid development of...*; *Despite recent advances...*; *In today's fast-paced world*. Abrir con el problema, la fricción o la pregunta concreta.
- **Énfasis anunciado:** *It is worth noting that*, *Importantly,*, *Interestingly,*, *Notably,*, *Clearly,*, *Obviously,*, *Needless to say*. Dejar que la posición y la evidencia carguen el peso.
- **Adverbios huecos:** *really*, *just*, *literally*, *genuinely*, *simply*, *actually* (sólo énfasis), *deeply*, *fundamentally*, *inherently*, *inevitably*.
- **Contrastes inventados (`not X, but Y`):** *It is not merely X; it is Y*; *The barrier isn't data—it's interpretation*. Afirmar Y directo salvo que el texto identifique quién sostiene X (p. ej. *Unlike Fama and French (1993), we...*).
- **Cláusulas finales en `-ing` superficiales:** *..., highlighting the importance of...*; *..., underscoring the enduring role of...*; *..., shedding light on...*. Cortar o reemplazar por un verbo finito con evidencia.
- **Cautela apilada y falsa modestia:** *may potentially suggest*, *could arguably be*, *this simple attempt*, *our modest contribution*, *we do not claim to...*. Dejar **un** calificador preciso donde haya incertidumbre real y afirmar directo lo que la tabla o la prueba muestra.
- **Etiquetas inventadas sin definir (*coined labels*):** *certification protocol*, *verification layer*, *safeguard mechanism*, *trust framework*. Reemplazar por lo que realmente se hace (*we check feasibility and recompute the objective*).
- **Prosa tipo bitácora (*work-log prose*) en métodos y pruebas:** quitar detalles de ejecución sin efecto sobre resultados (nombres de scripts, *sanity checks*, tolerancias de depuración, semillas internas irrelevantes) y describir el estimador, el algoritmo y la condición exacta del resultado.
- **Falsa agencia:** *the data tells us*, *the complaint becomes a fix*, *the market rewards* (cuando conviene nombrar al agente: *buyers pay for*, *we infer from the sample*).
- **Calcos del español en inglés:** cuidar artículos (*the* / *a* / ∅), incontables (*research*, *information*, *evidence*), preposiciones (*different from*, *consistent with*, *depend on*), *which* vs *that*, y evitar *make a contribution to* o cadenas de *so as to*.

---

## 3. Antes → después (finanzas, economía y cuántica)

| Antes (estilo IA) | Después (prosa académica/financiera) |
|---|---|
| *In today's ever-evolving financial landscape, carry trades play a pivotal role—not merely as a yield strategy, but as a barometer of global liquidity, underscoring the intricate interplay between funding costs and risk premia.* | *Carry trades price the trade-off between funding costs and expected depreciation. When dollar funding tightens, returns turn negative and volatility clusters across target currencies.* |
| *It is worth noting that our comprehensive backtest may potentially suggest that the strategy delivers robust performance, shedding light on its transformative implications for practitioners.* | *Net of fees and slippage, the strategy returns 4.1% per year with a 0.62 Sharpe ratio over 2018–2025 (Table 3). Results depend on the assumed borrow rate; a 150 bps shock cuts the Sharpe ratio to 0.28.* |
| *We introduce a novel verification pipeline that serves as a cornerstone safeguard mechanism, seamlessly checking every constraint before execution.* | *Before execution, we check feasibility against the three budget constraints and reject portfolios that exceed the 5% turnover cap.* |
| *Despite recent advances, estimating T-gate counts remains challenging. This section delves into resource estimation, paving the way for practical FTQC deployments.* | *T-gate counts drive fault-tolerant runtime for option pricing. We estimate logical qubits and circuit depth under a 10⁻³ physical error rate (Section 4).* |
