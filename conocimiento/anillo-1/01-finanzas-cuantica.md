# Área 1 · Economía, Finanzas Cuantitativas, Riesgo y Cuántica

Última actualización verificada: **2026-12-15**.

## Pata A · Finanzas cuantitativas, microestructura y riesgo (stack 2025–2026)

| Foco | Herramienta / Referencia (URL + fecha) | Uso directo | Límite / trampa |
|---|---|---|---|
| **Ticks y alta frecuencia** | `Polars 2.0/2.2` (`2026-10/11`, [releases](https://github.com/pola-rs/polars/releases)) + `DuckDB 2.0 LTS` (`2026-10-21`, [releases](https://github.com/duckdb/duckdb/releases)) | Pipelines sin GIL para *Hayashi–Yoshida*, efecto Epps y agregación local masiva | `Polars 2.0` exige orden explícito antes de `group_by`/`join`; extensión `finance` de DuckDB es comunitaria |
| **Market-making y L2/L3** | `NautilusTrader v2.0rc11` (`2026-12`, [releases](https://github.com/nautechsystems/nautilus_trader/releases)) + `hftbacktest v0.9.4` (fines `2025`, [releases](https://github.com/nkaz001/hftbacktest/releases)) | Simulación event-driven Rust+PyO3 para *Avellaneda–Stoikov* con cola L2/L3 y latencia real | Curva alta en Rust/PyO3; Nautilus v2 sigue en RC; la validez depende de datos L2/L3 reales |
| **Carteras y backtest sin fuga** | `skfolio v1.17.1` (`2026-12-14`, [releases](https://github.com/skfolio/skfolio/releases); `DistributionallyRobustCVaR` con costos/fees y ratios con *turnover*) + `Riskfolio-Lib 7.4` ([repo](https://github.com/dcajasn/Riskfolio-Lib)) | MV, CVaR/DR-CVaR, HRP, BL y NCO integrados con `CombinatorialPurgedCV` (`sklearn`) y `cvxpy` | `CPCV` mitiga solapamiento, pero no cura sobreajuste múltiple ni cambios de régimen |
| **Opciones y griegas** | `QuantLib 1.41` (`2026-01-13`, [releases](https://github.com/lballabio/QuantLib/releases)) | Valuación, superficies de volatilidad implícita y griegas Vanna–Volga | Exige wrappers cuidadosos para calibración masiva sin fuga |
| **DeFi / LVR (frontera)** | [arXiv:2508.02971](https://arxiv.org/abs/2508.02971) (`2025-08-05`) · [arXiv:2505.05113](https://arxiv.org/abs/2505.05113) (`2025-05`) | Valuar LVR en CFAMMs como theta de opción perpetual CI y bajo tiempos de bloque fijos | Asume difusión continua; en shocks extremos la distribución de IL y LVR diverge |
| **Volatilidad rugosa + *Signatures*** | [arXiv:2508.07151](https://arxiv.org/abs/2508.07151) (`2025-08-12`) · [arXiv:2505.08623](https://arxiv.org/abs/2505.08623) (rev `2026-09`) | Pricing americano con Hurst $H(t)$ vía RFF/*signatures* y calibración conjunta SPX/VIX ("Grey" rBergomi) | Sensible a truncamiento de firma y ruido de superficie; requiere aceleración GPU |
| **Riesgo sistémico en redes** | GNNs/(X)PENNs en Eisenberg–Noe (*SIAM J. Fin. Math.* `2026`, [arXiv:2410.07222](https://arxiv.org/abs/2410.07222)) | Asignación óptima de capital respetando simetría de permutación en redes interbancarias | Exposiciones bilaterales rara vez públicas y escasez de cascadas históricas reales |

## Pata B · Computación cuántica aplicada a finanzas (Maestría + focos complementarios)

### 1. Núcleo relevado (con fuentes primarias 2025–2026)
- **Monte Carlo y colas cuánticas (`QAE` / `IQAE` / `QAMC`):** *speedup* cuadrático asintótico $O(1/\epsilon)$ en pricing multidimensional, autocallables y CVaR ([arXiv:2601.04049](https://arxiv.org/abs/2601.04049) `2026-01-07`; [arXiv:2507.19039](https://arxiv.org/abs/2507.19039) `2025-07`).
- **Optimización combinatoria (`QAOA` con *XY-mixers*):** evita penalidades blandas y *barren plateaus* en cardinalidad QUBO ([arXiv:2602.14827](https://arxiv.org/abs/2602.14827) `2026-02-16`), pero los benchmarks frente a solvers clásicos siguen dando ganador al **MIP clásico en segundos** ([arXiv:2509.17876](https://arxiv.org/abs/2509.17876) rev `2026-07`).
- **SDKs híbridos reales:** `Qiskit SDK v2.3` (`2026-01-22`, [releases](https://github.com/Qiskit/qiskit/releases); nota: `qiskit-finance` pasó a mantenimiento comunitario), `PennyLane v0.45` (`2026-05/06`, [releases](https://github.com/PennyLaneAI/pennylane/releases), compilación `qjit` Catalyst + plantillas QRAM + *FTQC resource estimation*; en seguimiento `v2.0.0b1` `2026-12-14` con `Catalyst qjit` + `Lightning` + *resource profiling* unificado en venv separado, no coexiste con Classic `<=0.45.1`) y `NVIDIA CUDA-Q v0.13.0` (`2025-11-18`, [releases](https://github.com/NVIDIA/cuda-quantum/releases), emulación multi-GPU).

### 2. Focos complementarios de alto valor *(líneas sugeridas para integrar con el plan de estudio — verificar detalle técnico vía Anillo 2 al iniciar cada materia)*
1. **Tensor Networks / Algoritmos *Quantum-Inspired* (`MPS` / `MPO`):** resolución de PDEs de Black–Scholes / Heston multidimensionales, *basket options* y cópulas — corren en **CPU/GPU clásico hoy**, puente ideal entre matemática cuántica y valor inmediato.
2. **`QSVT` y *Quantum PDE Solvers*:** *Quantum Singular Value Transformation* como marco unificador para álgebra lineal cuántica y ecuaciones financieras (Black–Scholes, Fokker–Planck, HJB).
3. **Criptografía Post-Cuántica (`PQC`) y riesgo en Blockchain/DeFi:** impacto algorítmico (Shor) sobre `ECDSA/secp256k1` en redes abiertas/AMMs y transición a estándares NIST (`ML-KEM` / `ML-DSA`) — conexión directa con tus análisis DeFi.
4. **Quantum Annealing vs. Simulated/Digital Annealing vs. MIP clásico:** optimización discreta (carteras, *settlement*, ruteo) siempre benchmarkeada contra solvers exactos (`HiGHS` / `SCIP` / `Gurobi`).
5. **Quantum Walks en grafos financieros:** modelado de difusión y contagio en redes de crédito e interbancarias.
6. **FTQC Resource Estimation:** conteo estricto de *T-gates*, qubits lógicos y reloj físico como estándar científico para evaluar factibilidad frente a GPU clásica.

### 3. Guardarraíl anti-hype obligatorio (UCL Center for Quantum Finance)
Según la revisión crítica [arXiv:2604.08180](https://arxiv.org/abs/2604.08180) (`2026-04-09`): **QRAM no existe en hardware NISQ**, cargar distribuciones arbitrarias puede borrar la ventaja asintótica, gran parte del QML lineal sufre *dequantization* clásica, y sin hardware tolerante a fallas (**FTQC**) ni `QAE` ni `QAOA` vencen a Monte Carlo en GPU o MIP clásico. Toda corrida cuántica en `guild` se rotula como **investigación / emulación / estimación de recursos**, nunca producción financiera.

## Feeds en Radar Continuo
- `https://rss.arxiv.org/rss/q-fin` · `https://rss.arxiv.org/rss/quant-ph` · `https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search?page=1&perPage=10` · `https://github.com/skfolio/skfolio/releases` · `https://github.com/PennyLaneAI/pennylane/releases`
