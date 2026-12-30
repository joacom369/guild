# Workflows, nodos tipados y diagramas (gramática estilo n8n)

Dueño único: `foreman`. Define cómo estructurar trabajos multi-fase como un grafo tipado con contratos de interfaz y diagramas visuales claros.

## 1. Propósito y alcance

- **Estándar agnóstico:** esta gramática no se ata al esquema JSON ni a versiones puntuales de n8n; ordena el trabajo dentro de `guild` y viaja entre plataformas.
- **Traducción 1 a 1:** si `foundry` decide materializar un flujo en una instancia real (escalón 6 o 7), cada nodo, router, pausa y rama de error de este contrato se mapea directo a nodos reales de n8n.
- **Orquesta, no legisla:** `foreman` fija la interfaz entre nodos (qué entra, qué sale, cómo vuelve si falla y dónde espera al usuario); las reglas de contenido y calidad interna siguen siendo de cada skill dueña.

## 2. Anatomía de un workflow (`guild` ↔ n8n)

Un trabajo complejo se diseña de izquierda a derecha con seis piezas:

1. **Trigger + Input Validation:** qué dispara el flujo (pedido del usuario, evento o cron) + lectura inicial de contexto (`pulso.py`, `ESTADO.md`) y validación temprana de pregunta, variables y alcance (`provenance`) antes de gastar cómputo.
2. **Nodo tipado:** toda unidad de trabajo declara su ficha mínima:
   - `ID` y nombre por lógica de negocio (`[Oficio] Acción · salida`);
   - `Oficio dueño` (skill responsable);
   - `Tipo` (`Trigger`, `Router/IF`, `Ingesta`, `Transform`, `Build`, `Sub-Workflow`, `Merge`, `Wait`, `QA Gate`, `Action`, `Scheduler`);
   - `Entrada` esperada;
   - `Salida / Contrato` verificable;
   - `Error / Reintento` (a qué nodo vuelve o qué fallback aplica);
   - `Idempotencia` (cómo corre de nuevo sin duplicar efectos ni pisar evidencia).
3. **Router (`IF / Switch`):** bifurcación por criterio explícito (veredicto de `compass` o clasificación de tarea en [ciclo.md](ciclo.md)), nunca saltos implícitos.
4. **Sub-Workflow y Fan-Out / Fan-In:** ramas en paralelo para investigación, extracción, pantallas o lentes (`tokenwise`, `lenses`). Cada rama recibe un contrato acotado de entrada/salida y converge en un nodo `Merge` obligatorio: ninguna rama queda suelta sin síntesis ni control.
5. **Wait (Human-in-the-Loop):** pausa bloqueante en los cortes de la regla 2 de [SKILL.md](../SKILL.md) y antes de cualquier escritura externa (`herald`). Hasta que el usuario aprueba, la rama siguiente no arranca.
6. **QA Gate + Error Workflow (Retorno y Saga):** `hallmark` valida el entregable contra sus salidas; si dice «no sale», dispara una rama de error al nodo dueño del problema según [ciclo.md](ciclo.md) (§ Retornos), jamás un parche cosmético sin corregir el origen. Para acciones externas en `herald`, el camino de compensación o deshacer queda registrado en `ESCRITURAS.md` (patrón Saga).

**Higiene operativa:**
- **Idempotencia:** cada extracción o corrida escribe en carpeta o versión nueva con `FICHA.json` / `CORRIDA.json` y hash; si se relanza, no corrompe ni pisa la corrida anterior.
- **Reintentos acotados:** máximo 2 intentos locales con diagnóstico antes de escalar o cortar (nunca loops ciegos).
- **Clearing y checkpoint intra-sesión:** en sesiones largas o antes de compactar, asentar tramo, rutas/hashes verificados, decisiones y bloqueos en `ESTADO.md` y purgar/no arrastrar salidas crudas viejas de herramientas en el hilo para evitar *context rot* (el mecanismo de compactación vive en cada adaptador).
- **Laboratorio vs producción:** prototipar, correr en muestra y verificar visualmente antes de tocar el repositorio o entorno definitivo.

### Integrador serializado para código en paralelo

Aplica sólo cuando varios constructores de código corren en paralelo (`worktree`, `workspace: share` o `swarm`). Nunca reemplaza la aprobación humana (`herald` y `foreman` regla 5):

1. **Escritor único (`sole writer`):** sólo el integrador escribe en la rama de integración; las ramas de trabajo nunca se mezclan directamente entre sí.
2. **Lotes chicos (`<= 3`) y núcleo solo (`Core solo`):** integrar como máximo 3 cambios independientes por lote; los cambios sobre archivos o contratos centrales corren solos.
3. **SHA exacto + `git bisect` fail-closed:** correr la verificación sobre el SHA exacto del lote; si falla, aislar con `git bisect` (sin *silent skips*), rebotar únicamente el cambio culpable y aterrizar los limpios.

## 3. Ficha canónica de nodos por oficio

| Oficio | Tipo de nodo | Concepto operativo | Entrada mínima | Salida / Contrato | Falla / Retorno | Idempotencia / Pausa |
|---|---|---|---|---|---|---|
| `foreman` | `Trigger` / `Wait` | Abre sesión, arma grafo, coordina tramos, pausa en cortes y cierra | Pedido, `ESTADO.md`, `pulso.py` | Plan/grafo, líneas de tramo, acta de cierre | Falta info o falla doble → consulta al usuario | Sin efectos destructivos; aplica pausas de la regla 2 |
| `provenance` | `Input Validation` | Encuadra pregunta, separa variables/parámetros/supuestos y fija nivel de conclusión | Pedido e insumos iniciales | Alcance, rótulos de cifras y nivel de prueba | Supuesto cae o conclusión no se sostiene → replantear | Sólo lectura/encuadre; pausa si cambia el alcance |
| `compass` | `Router / IF` | Evalúa si una técnica, modelo o tablero aplica al caso | Pregunta y contexto | Veredicto (`aplica` / `no aplica` / `todavía no`) + motivo | «No aplica» / «todavía no» → redirige a solución simple | Pausa humana obligatoria para decidir método |
| `lenses` | `Fan-Out` + `Merge` | Abre ángulos independientes antes de decisiones o rondas grandes y sintetiza | Decisión, automatización o ronda | 2–3 opciones con desacuerdos y registro en `LENTES.md` | Propuesta inviable → se descarta con motivo anotado | Sólo lectura/propuesta; síntesis va al usuario |
| `tokenwise` | `Sub-Workflow` | Define si conviene delegar, modelo, presupuesto y ficha entrada/salida | Sub-tareas independientes y cuota | Ficha de delegación con comprobación de salidas | Rama incompleta o sin chequeo → reencargo acotado | Contratos por archivo/rama sin pisarse; aviso si gasta fuerte |
| `quarry` | `Ingesta` | Estima, prueba muestra, pagina contra total, guarda foto con hash y perfila | Fuente, consulta y período | Carpeta con datos crudos, `FICHA.json` y `perfil.py` | Total no cierra o esquema roto → re-extraer / abortar | Carpeta nueva por extracción; pausa antes de extracción grande |
| `sherpa` | `Ingesta` (lectura) | Lee fuentes conectadas del día y arma línea de tiempo unificada con conteos | Fuentes conectadas y ventana | Resumen clasificado con enlaces, descartes y conteos | Fuente cae o identidad dudosa → marca faltante arriba | Sólo lectura; nunca marca leído ni responde |
| `assay` | `Transform / Code` | Ejecuta análisis o modelo reproducible con partición, diagnóstico y sensibilidad | Foto verificada (`FICHA.json`) y método | `corrida.py`, salidas, `CORRIDA.json` y diagnóstico | Diagnóstico falla → vuelve a ajustar método o datos | Semilla fija y carpeta nueva por corrida; pausa si cae supuesto |
| `kiln` | `Build / Render` | Diseña y construye páginas, tableros, informes o planillas con vista real | Salidas verificadas o brief + diseño | Entregable + capturas (`foto_pagina.py`) | Quiebre visual o de lectura → corrige y re-captura | Build en laboratorio/rama antes de producción; pausa en dirección |
| `reel` | `Build / Media` | Produce guion, tabla de tomas y video/motion programático MP4 o 2.5D | Brief, fuentes verificables (si hay cifras) y audio | MP4 + `hoja_contacto.py` revisada | Tope de 2 rondas de ajuste o desfase → revisar guion/tomas | Renders versionados por pase; pausa en storyboard/dirección |
| `hallmark` | `QA Gate` | Cruza cada cifra contra salidas (`cifras.py`), chequea identidades y lectura final | Entregable y salidas de cálculo | Acta (`sale` / `observaciones` / `no sale`) | «No sale» → dispara Error Workflow al nodo dueño | Sólo control; si «no sale», bloquea entrega salvo decisión humana |
| `herald` | `Action` (externa) | Ejecuta escrituras externas, envíos, publicaciones o borrados irreversibles | Borrador exacto y destinatario/destino | Acción ejecutada + registro y deshacer en `ESCRITURAS.md` | Error de envío/estado → ejecuta compensación (`Saga`) | **Pausa `WAIT` obligatoria por acción puntual**; nunca en lote ciego |
| `foundry` | `Scheduler / Factory` | Evalúa si una tarea repetida vale la pena, arma su molde y mide su predicción | Tarea repetida, frecuencia y riesgo | Escalón (1–7), artefacto, control y fila en `AUTOMATIZACIONES.md` | Si falla medición o genera ruido → baja escalón o apaga | Nace con alerta ante falla silenciosa; pausa al elegir escalón |

**Oficios compañeros y de dominio:** `ponytail` actúa dentro de nodos `Transform`/`Build` sobre código (cambio mínimo + tests antes de cerrar); `impeccable`, `design-taste-frontend` y `dataviz` asisten nodos `Build` de interfaz/gráficos; las skills de dominio fijan vocabulario, sistemas de verdad y permisos de sólo lectura en nodos de `Ingesta` y `Transform`.

## 4. Estándar de diagramas Mermaid (estilo canvas n8n)

Reglas visuales para cualquier diagrama de flujo del gremio:
- **Dirección:** `flowchart LR` (izquierda → derecha), evitando cruces de líneas.
- **Sticky Notes por dominio:** agrupar los nodos en `subgraph` semánticos con color suave (`Disparo y Encuadre`, `Decisión y Ramas`, `Ingesta y Cómputo`, `Construcción y Acción`, `Control y Error`).
- **Nombres de negocio:** `[Oficio] Verbo + objeto · artefacto` (ej. `[quarry] Extraer ventas · FICHA.json`).
- **Convención de formas y aristas:**
  - Nodo estándar: `n1["[oficio] Acción · salida"]`
  - Router: `r1{"[compass] ¿Aplica?"}`
  - Sub-workflow / Fan-Out: `s1[["[tokenwise] Ramas en paralelo"]]`
  - Pausa humana (`Wait`): `w1(["WAIT · humano · aprobar ..."])`
  - Flujo normal: `-->`
  - Rama de error, retorno o compensación: `-. falla / retorno .->`

### Plantilla lista para copiar (`ESTADO.md` o plan de Fase 2)

```mermaid
flowchart LR
  classDef trigger fill:#E8F1FF,stroke:#3B82F6,color:#0F172A
  classDef logic fill:#FEF3C7,stroke:#D97706,color:#0F172A
  classDef build fill:#DCFCE7,stroke:#16A34A,color:#0F172A
  classDef waitNode fill:#FCE7F3,stroke:#DB2777,color:#0F172A
  classDef errorNode fill:#FEE2E2,stroke:#DC2626,color:#0F172A

  subgraph S1["1 · Trigger y Encuadre"]
    direction TB
    T(["[foreman] Pedido + pulso.py"]):::trigger
    P["[provenance] Pregunta y supuestos"]:::trigger
    T --> P
  end

  subgraph S2["2 · Decisión y Ramas"]
    direction TB
    C{"[compass] ¿Técnica aplica?"}:::logic
    W1(["WAIT · humano · aprobar método"]):::waitNode
    TW[["[tokenwise] Sub-flujos paralelos"]]:::logic
    C --> W1 --> TW
  end

  subgraph S3["3 · Ingesta, Cómputo y Build"]
    direction TB
    Q["[quarry] Foto + FICHA.json"]:::build
    A["[assay] corrida.py + CORRIDA.json"]:::build
    K["[kiln] Entregable + capturas"]:::build
    Q --> A --> K
  end

  subgraph S4["4 · QA, Acción y Error"]
    direction TB
    H{"[hallmark] ¿Cifras y lectura OK?"}:::errorNode
    W2(["WAIT · humano · herald / entrega"]):::waitNode
    R["[foreman] Cierre + ESTADO.md"]:::trigger
    H -->|sale| W2 --> R
  end

  P --> C
  TW --> Q
  K --> H
  H -. no sale: error de datos .-> Q
  H -. no sale: error de cálculo .-> A
  H -. no sale: error visual .-> K
```

| Nodo | Oficio | Entrada | Salida / Contrato | Error / Retorno | Idempotencia / Pausa |
|---|---|---|---|---|---|
| `T → P` | `foreman` + `provenance` | Pedido + contexto | Alcance y rótulos | Replantear alcance | Sólo lectura |
| `C → W1` | `compass` + `foreman` | Alcance | Veredicto de técnica | Camino simple si no aplica | `WAIT` humano obligatorio |
| `Q → A → K` | `quarry` → `assay` → `kiln` | Fuente + método | `FICHA.json`, `CORRIDA.json`, capturas | Vuelve al nodo dueño | Carpetas nuevas por corrida |
| `H → W2` | `hallmark` + `herald` | Entregable + salidas | Acta + acción externa logueada | Error workflow según tabla | `WAIT` antes de escribir afuera |

## 5. Cuándo usar plan corto vs grafo completo

- **Plan corto** (las 5 líneas de [SKILL.md](../SKILL.md) § 3): tareas lineales de hasta 3 fases, sin ramas condicionales ni subagentes en paralelo.
- **Grafo completo** (diagrama Mermaid + tabla de contratos): trabajos de 4 o más fases, flujos con bifurcaciones (`compass` / `lenses`), delegación en paralelo (`tokenwise`), migraciones/integraciones, acciones externas (`herald`) o automatizaciones repetitivas (`foundry` escalón 6–7).
