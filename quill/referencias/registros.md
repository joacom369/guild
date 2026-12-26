# Registros de escritura (`quill`)

Los cuatro registros fijan tono, densidad y tolerancia estilística sin imponer una macroestructura de secciones (esa se acuerda por proyecto).

| Registro | Cuándo | Español | Inglés |
|---|---|---|---|
| `paper` | Tesis, artículo académico, *working paper*, ponencia | Impersonal con `se` o el trabajo/autor como sujeto concreto; rigor y terminología disciplinar estable; cautela calibrada al test estadístico; cero coloquialismos ni adjetivos promocionales. | Voz estándar del campo (`we show`, `we find`, `suggests`, `is consistent with`, `prove` sólo en pruebas formales); resultados con sus condiciones y supuestos; cero *work-log prose*. |
| `informe` | Informe técnico-económico, *research note*, *financial memo*, reporte para directorio | Conclusión o veredicto al frente cuando hay decisión; párrafos cortos a medios (40–95 palabras); cifras con período, unidad y fuente (`provenance`); tono sobrio argentino/directo sin burocracia. | Estilo *BIS Quarterly Review / Fed note / quant memo*: conclusión primero, alta densidad de señal, tablas limpias, cero *throat-clearing* ni *sales language*. |
| `poster` | Póster científico, resumen ejecutivo, texto de lámina o presentación | Frases breves con verbo y dato; cero transiciones de relleno (*en primer lugar*, *por otro lado*); títulos que anuncian el hallazgo; dos ítems precisos mejor que tres genéricos. | Estilo telegráfico legible a distancia: verbo concreto + número + condición; sin *em-dashes* ni frases eslogan. |
| `divulgacion` | Ensayo técnico, artículo de portfolio, explicación para lector informado no especialista | Ritmo más vivo, ejemplos concretos, preguntas genuinas puntuales si aportan, sin jerga innecesaria ni tono motivacional de redes (*broetry*). | Prosa editorial clara estilo *FT Alphaville / Economists' essays*: metáfora sólo si aclara un mecanismo real, cero clichés de LinkedIn o *launch copy*. |

## Diferencias clave por registro en `prosa.py`

- **Largo de oración:** en `paper` es normal un rango más amplio (mediana 20–28 palabras en ES, 18–26 en EN, CV ≥ 0,40). En `poster` predominan oraciones más cortas y directas (mediana 8–16 palabras).
- **Voz pasiva e impersonalidad:** en `paper` es válida y frecuente (`se estimó`, `is estimated`); en `informe` y `divulgacion` conviene alternarla con sujeto concreto cuando aclara quién hace qué.
- **Marcadores discursivos:** en `paper` e `informe` no se fuerzan giros coloquiales (*la verdad es que*, *digamos*, *honestly*). La naturalidad sale de la sintaxis directa, el ritmo variado y la ausencia de muletillas IA.
- **Términos técnicos repetidos:** mantener el mismo nombre para el mismo objeto es señal de precisión en los cuatro registros; el carrusel de sinónimos es error de claridad.

## Qué NO se corrige porque sí

Mediciones de corpus muestran que estos rasgos **no** prueban autoría de IA por sí solos y no justifican reescritura mecánica:
- Variación desigual de largo de párrafo o de oración.
- Uso legítimo de pasiva refleja o impersonal en ciencias económicas y exactas.
- Repetir el nombre técnico exacto en lugar de sustituirlo por un pronombre ambiguo.
- Enumeraciones de contenido real (variables, supuestos, conjuntos de datos, escenarios).
- Preguntas reales dentro del cuerpo cuando ordenan el problema.

## Prosa de Working Paper: separación entre relato y trazabilidad técnica

En *working papers* e informes técnicos (ES y EN) se aplican tres reglas editoriales adicionales:

- **Cero monoespaciado en prosa:** no usar backticks ni tipografía `Consolas`/`Courier` en el cuerpo narrativo, tablas, notas ni referencias; toda la lectura mantiene una única familia serif/editorial coherente.
- **Separar relato económico de telemetría de auditoría:** evitar nombres de archivo (`.csv`, `.xlsx`, `.py`, `.log`), códigos internos de hoja o columna (`A.x.x`, `snake_case`) y métricas de paridad o motor incrustadas en los párrafos principales. Toda esa trazabilidad se concentra en las notas de cuadro y en una «Nota metodológica y trazabilidad» breve antes de Referencias (o en el Apéndice técnico).
- **Paréntesis contenidos:** desdoblar oraciones recargadas de incisos parentéticos para sostener lectura fluida sin perder precisión ni cifras.
