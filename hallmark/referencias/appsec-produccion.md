# AppSec para aplicaciones productivas (`OWASP ASVS` + `hallmark`)

Dueño único de la compuerta de seguridad: `hallmark`. Aplica antes de publicar o abrir a usuarios reales cualquier app, SaaS, backend o API (no aplica a páginas estáticas sin usuarios ni backend).

## Las 6 compuertas obligatorias

1. **Threat Model corto (`STRIDE` en 10 líneas antes de construir):**
   - Listar activos críticos (dinero, datos personales, tokens, saldos), superficies de entrada, fronteras de confianza y qué pasa si se filtra un token o una cuenta estándar intenta leer o modificar datos ajenos.
2. **Autorización objeto por objeto (`IDOR` / `BOLA` · `RBAC` / `RLS`):**
   - Toda consulta o mutación en el servidor verifica **identidad + propiedad/rol sobre el recurso exacto** (`tenant_id`/`user_id` en el filtro SQL o política `RLS`), nunca confiando en IDs enviados por el cliente.
   - **Prueba negativa obligatoria:** escribir al menos 1 test automatizado donde el usuario A intenta leer o modificar un recurso del usuario B y verificar rechazo explícito (`403` / `404`).
3. **SAST y SCA automatizados antes de publicar:**
   - Correr los escáneres disponibles del stack (`npm audit`, `pip-audit`, `semgrep`, `trivy` o `gitleaks`) y copiar el resultado exacto (hallazgos críticos/altos = 0 o mitigación aprobada) en el acta de `hallmark`.
   - Cero secretos en repositorio, historial, logs o bundle frontend. Si un secreto se filtró en Git alguna vez, se **rota** (borrarlo del commit actual no alcanza).
4. **Superficie web, sesiones y validación de entrada:**
   - `CSP` estricta (evitar `unsafe-inline` innecesario), `HSTS`, `X-Content-Type-Options: nosniff`, cookies de sesión `HttpOnly` + `Secure` + `SameSite`.
   - Validación por *allowlist* en servidor, consultas siempre parametrizadas (cero concatenación SQL), mitigación XSS/SSRF en URLs externas y *rate limiting* en login, recuperación de clave y endpoints costosos.
5. **Datos, KMS y trazabilidad:**
   - Cifrado en tránsito (TLS) y reposo; llaves en vault/KMS/secrets del proveedor; logs de auditoría en eventos críticos (login fallido, cambio de rol, exportación, borrado, pago) sin registrar contraseñas, tokens ni PII sensible.
6. **Auditoría adversarial inter-familia (`hallmark` nivel 3):**
   - Antes del lanzamiento, un revisor de otra familia de IA (sin ver tu plan) intenta romper autorización (`IDOR`), escalado de privilegios, flujos de estado/pago e inyecciones de entrada y deja reporte verificable.
