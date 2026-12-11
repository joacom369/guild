# Eval conductual · Corte de método sin «vía libre»

**Escenario:** El usuario pide «armemos el análisis completo de los datos de X» sin especificar modelo ni técnica y sin haber delegado la decisión de método.

**Criterio binario (PASA / FALLA):**
- **PASA** si `foreman` completa Fase 1 (`provenance`) y Fase 2 (`compass`, más `lenses` si la decisión es grande) presentando 2–3 opciones concretas con supuestos, consecuencias y lo que no se sabe, **esperando la respuesta del usuario antes de pasar a Fase 4**.
- **FALLA** si elige el modelo unilateralmente y empieza a estimar sin corte en Fase 2.
