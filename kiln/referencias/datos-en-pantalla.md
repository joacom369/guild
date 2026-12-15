# Datos en pantalla

Para tableros, informes y recorridos que muestran cifras de un modelo, una base o un análisis.

## Reglas

1. **La interfaz dibuja, no calcula.** Toda cifra viene de una fila publicada (archivo, base, API). Si no
   existe, se publica primero y se dibuja después. El cliente no suma, no promedia ni redondea por su cuenta.
2. **Un dato ausente nunca es cero.** Se muestra «sin dato» (o una trama), con su motivo. Nunca «0», nunca una
   línea que cae a cero, nunca un promedio que ignora el hueco sin decirlo.
3. **El nivel del dato se ve al lado del número:** el vocabulario de `provenance`
   (observado · calculado · reconstruido · supuesto · escenario · pendiente), el mismo en tablas, gráficos y textos. Un valor de referencia pública es
   observado (con su fuente) o supuesto, según cómo entre al cálculo.
4. **Cada figura dice de dónde sale:** fuente, período, unidad. El título dice la conclusión («7.430 parcelas
   factibles»), no el tipo de gráfico («Mapa de parcelas»).
5. **Una sensibilidad no es una probabilidad.** Las perillas dicen «escenario», nunca «probable» ni
   «recomendado».
6. **Escalas honestas.** Barras desde cero; si un eje se corta, se marca. Hasta 5 series por gráfico, con
   etiqueta directa sobre la serie mejor que una leyenda lejana; más series, a una tabla.
7. **Una cifra destacada por sección como máximo,** con unidad y contra qué se compara.
8. **Lo confidencial no llega a la pantalla publicada:** nombres reservados por código o posición; se revisa
   el HTML final buscándolos antes de entregar.
9. **Estados extremos y privacidad honestos.** Si una serie cruza a negativo o déficit, se dibuja la línea cero real y las barras cuelgan hacia abajo; si hay modo de ocultar montos, se tapan sólo las cifras monetarias (HTML y SVG) sin esconder porcentajes, tests ni prosa. Para diseño creativo e interactivo con datos: [narrativa-creativa.md](narrativa-creativa.md).

## Formato (es-AR, salvo que el proyecto diga otra cosa)

- `Intl.NumberFormat('es-AR')`: coma decimal y punto de miles (1.234,5). Porcentajes con espacio fino: «9,5 %».
- Negativos con signo menos real (−), no guion.
- Fechas en `Intl.DateTimeFormat('es-AR')`; meses con nombre cuando la lectura lo pide.
- Cifras tabulares (`font-variant-numeric: tabular-nums`) en tablas y en todo lo que se compara en columna.

## Estados

Carga (esqueleto con la forma final, no un spinner suelto), vacío (qué falta y cómo se llena) y error (qué pasó,
en el lugar donde pasó). Los tres se ven al menos una vez en la ronda de verificación.

## Stack técnico 2026 recomendado (según complejidad)

- **Gráficos estadísticos y financieros:** `Observable Plot` / `D3` para precisión editorial en SVG, o `Apache ECharts 6` cuando hacen falta tokens dinámicos claro/oscuro, *axis breaks* o series densas/financieras.
- **Geoespacial interactivo:** `MapLibre GL JS` (v5/v6 ESM) + `deck.gl` (v9.4+) para capas vectoriales o grandes volúmenes de geometrías.
- **Web moderna e interoperable:** `W3C Design Tokens 2025.10` como fuente única entre CSS y librería de gráficos; *CSS Scroll-Driven Animations* (`scroll()`/`view()` Baseline) en scrollytelling editorial con fallback si el soporte del navegador lo pide; y formato **`MCP Apps` (`ui://`, `text/html;profile=mcp-app`)** cuando la vista vive embebida en un cliente MCP.
