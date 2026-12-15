# Frontera de modelado y controles obligatorios (2026)

Referencia operativa de `assay` (los axiomas siguen siendo de `provenance` y la elección de técnica de `compass`). Todo modelo moderno falla si se saltea su trampa clásica:

1. **Backtest financiero y tabular con solapamiento (`skfolio` `CPCV` / *walk-forward* purgado):**
   - Nunca usar K-Fold aleatorio en series o etiquetas superpuestas. Usar origen móvil con purga y embargo o `CombinatorialPurgedCV`.
   - Recordar el límite: purga + embargo evitan fuga por solapamiento, pero **no curan sobreajuste por probar decenas de especificaciones ni quiebres de régimen**. Contar todos los intentos sigue siendo obligatorio.
2. **Inferencia causal con cohortes o ML (`did`, `csdid`, `contdid`, `DoubleML`, `grf`):**
   - En DiD con adopción escalonada o dosis continuas, descartar TWFE ingenuo y controlar la definición del grupo de comparación (`nevertreated` vs. `notyettreated`) y el poder de los tests de pre-tendencias.
   - En `DoubleML`: *cross-fitting* respetando dependencia temporal y análisis de sensibilidad a confusores omitidos.
   - En `grf`: evaluar heterogeneidad mediante BLP/TOC, nunca interpretando hojas individuales como efectos causales.
3. **Econometría bayesiana (`PyMC 6`, `NumPyro`, `Stan`):**
   - Convergencia numérica ($\hat{R}$, ESS) valida el sampler, **no identifica causalidad**. Contrastar siempre sensibilidad a *priors* frente a estimadores frecuentistas robustos (`Newey–West` / cluster).
4. **Modelos espaciales y GNNs espaciales (`spreg`, `spatialreg`):**
   - Validar por *spatial block CV* (nunca aleatorio) y auditar residuos con `I` de Moran. Comparar siempre contra `SLX` + errores espacialmente robustos antes de aceptar modelos más complejos, y vigilar endogeneidad en matrices $W$.
5. **Conformal Prediction en series (`CPTC` / `MAPIE`):**
   - No aplicar Split Conformal estándar sobre series con quiebres sin verificar intercambiabilidad o usar métodos adaptativos ante *change points*; comparar ancho y cobertura (Winkler/interval score) contra cuantiles empíricos o `GARCH`.
6. **Foundation Models (`Chronos-2`, `Moirai 2.0`, `TimesFM 2.5`, `TabPFN-2.5`):**
   - Prohibido declararlos ganadores sin correr en la misma ventana los baselines clásicos (`AutoETS`, `AutoARIMA`, `SeasonalNaive`, `LightGBM`/`CatBoost`) con test formal (`Diebold–Mariano` o CRPS / `fev-bench`) y documentar el riesgo de *data leakage* si la ventana de evaluación cae en fechas previas al corte de preentrenamiento.
7. **Paridad numérica multi-motor (`Python / DuckDB / Polars ↔ R ↔ Stata 17`):**
   - En proyectos de doble o triple motor, conciliar salidas con tolerancia explícita (`< 1e-13` en cálculo determinista) y fijar orden explícito en `Polars 2.0` antes de exportar a Parquet/CSV para `Stata 17`.
