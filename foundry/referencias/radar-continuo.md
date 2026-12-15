# Radar Continuo de frontera (`foundry` escalón 3 + 7)

Automatiza el relevamiento de fuentes primarias curadas para no quedar atrás sin caer en blogs ni ruido.

## Qué hace y qué NO hace

- **Hace:** consulta los 18 feeds primarios (`arXiv`, `NBER`, `releases.atom` de repos clave, `llms.txt` y changelogs oficiales) definidos en [`../scripts/radar.py`](../scripts/radar.py), detecta ítems nuevos o cambios de hash y genera un reporte compacto para triage de 5 minutos.
- **NO hace:** nunca modifica `SKILL.md`, fichas de `conocimiento/` ni `~/.foreman/IDEAS.md` sin aprobación explícita del usuario.

## Uso manual o programado

```bash
python foundry/scripts/radar.py --autoprueba
python foundry/scripts/radar.py --limite-por-feed 3 --salida radar_reporte.md
```

- **Cadencia sugerida:** quincenal o mensual (escalón 7 vía `/schedule` si el usuario decide activarlo).
- **Filtro anti-hype en el triage:** antes de pasar una novedad a `~/.foreman/IDEAS.md` (estado `propuesta`), exigir fuente primaria fechada, qué problema real resuelve hoy y contra qué benchmark clásico compite.
