# Micro-estructura y formato anti-IA

Más allá del vocabulario, la prosa generada por IA se delata por **patrones de forma y ritmo**. Esta guía cubre la micro-estructura a nivel de oración, párrafo y tipografía (sin dictar la macroestructura del documento, que se decide en cada trabajo).

---

## 1. Rayas (`—`) como muletilla universal

Los modelos usan rayas (`—` y `---` en LaTeX) con mucha más frecuencia que el español académico real para incisos, giros dramáticos o aclaraciones.

- **Regla por defecto:** eliminar rayas en prosa nueva y revisada salvo que estén dentro de una cita textual o que la ficha de voz las pida expresamente.
- **Qué usar en su lugar:**
  - Explicación, evidencia o consecuencia directa → dos puntos (`:`).
  - Yuxtaposición de dos cláusulas equilibradas → punto y coma (`;`).
  - Aclaración técnica breve, unidad o recorte → paréntesis (`()`).
  - Inciso suave → comas (`, ... ,`).
  - Segunda idea completa → punto y seguido (`.`).
- **Excepciones legítimas:** rangos numéricos o de fechas con *en-dash* (`2020–2025`, `pp. 12–18`, `2--6` en LaTeX), nombres compuestos (`Karush–Kuhn–Tucker`), comandos/URLs y citas literales.

## 2. Listas mecánicas con negritas (`- **Etiqueta:** descripción`)

Patrón típico de salida de chatbot: repetir 3 a 7 viñetas donde cada una arranca con `- **Concepto:**` seguido de una explicación simétrica de dos líneas.

- **Cuándo cambiar:** cuando las viñetas son prosa disfrazada o repiten el mismo molde. Convertirlas en uno o dos párrafos integrados con lógica real, o reducirlas al dato que el lector necesita comparar (una tabla si hay atributos comparables).
- **Cuándo conservar:** pasos ejecutables en orden, definiciones que un lector nuevo busca rápido, avisos críticos o listas reales pedidas por el usuario.

## 3. Paralelismos negativos inventados

Estructuras como *«no es solo X, sino Y»*, *«no se trata de X, sino de Y»*, *«it is not merely X—it is Y»* o cadenas *«ni X, ni Y: es Z»*.

- Si nadie sostuvo X en el texto ni en la literatura citada, quitar la mitad negativa y afirmar Y directo.
- Conservar sólo cuando corrige una hipótesis explícita, un supuesto previo o un resultado citado (*«A diferencia de X, el modelo no supone mercados completos»*).

## 4. Tríadas forzadas (regla de tres)

Agrupar sistemáticamente adjetivos, beneficios o ejemplos en tríos simétricos (*«claro, conciso y accionable»*; *«innovation, inspiration, and impact»*).

- Probar cada elemento: si uno repite o rellena, dejar dos o uno.
- Si los tres son hechos distintos (tres departamentos, tres variables, tres escenarios reales), se conservan todos.

## 5. Párrafos fotocopia y metrónomo oracional

- **Metrónomo:** tres o cuatro oraciones consecutivas con casi la misma longitud y el mismo orden (sujeto + verbo + coma + cláusula). Romper una combinándola o dividiéndola en un corte lógico natural.
- **Párrafos fotocopia:** todos los párrafos con igual cantidad de oraciones, arrancando con conector de manual (*Además*, *Por otro lado*, *Sin embargo*) y cerrando con una frase-resumen de una línea (*«Eso es lo que marca la diferencia»*).
- **Cierres sentenciosos:** después de una cifra o un ejemplo, cortar cualquier oración final que sólo nombre la moraleja. Terminar en el dato, la condición o la consecuencia concreta.

## 6. Metanarración y residuo de chat

- Quitar preámbulos vacíos (*«En la siguiente sección exploraremos...»*, *«Antes de continuar, vale la pena...»*, *«A continuación se detalla lo siguiente:»*). Usar referencias cruzadas concretas sólo cuando ayudan a encontrar un resultado (*«véase el cuadro 3»*, *«Section 4 reports...»*).
- Quitar residuos de conversación (*«Excelente pregunta»*, *«Espero que sirva»*, *«Here is a summary»*, comentarios sobre límites de entrenamiento del modelo).
- Quitar dos puntos "teatrales" (*«La respuesta es simple:»*, *«The key insight:»*) cuando anuncian algo que conviene decir directo.

## 7. Higiene tipográfica y marcas invisibles

- **Caracteres invisibles:** eliminar siempre `U+200B` (zero-width space), `U+200C`/`U+200D`, `U+2060`, `U+FEFF` (BOM en medio del texto) y selectores de variación (`U+FE00–U+FE0F`, `U+E0100–U+E01EF`) fuera de emojis legítimos.
- **Homoglifos:** vigilar letras cirílicas o griegas mezcladas en palabras latinas (`а`, `е`, `і`, `о`, `р`, `с`).
- **Espacios de no separación (`U+00A0`):** mantenerlos sólo donde corresponden (unidades tipo `20 °C`, cifras con separador en LaTeX `~`); reemplazar los sueltos por espacio común.
- **Comillas y puntos suspensivos:** no mezclar estilos sin motivo en prosa propia (mantener `«»` o `""` consistentes; nunca tocar las comillas originales dentro de citas textuales). En prosa académica, reemplazar `…` decorativos por cierre firme o `...` coherente con el documento.
- **Nota honesta sobre *watermarking* estadístico:** esquemas a nivel de token (tipo SynthID) no son detectables leyendo caracteres. `quill` no pretende "evadir detectores"; busca calidad editorial real mediante precisión semántica, variación rítmica auténtica y respeto a la voz del autor.
