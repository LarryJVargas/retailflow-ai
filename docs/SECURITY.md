
# Security & Risk Management — RetailFlow AI

**Versión:** 1.0.0\
**Estado:** Quality Gate cerrado con GO condicionado al alcance de portfolio; riesgos residuales aceptados y SEC-02 cerrado dentro del alcance verificado.

Este documento describe el modelo de amenazas, los controles de seguridad implementados, las evidencias de validación y los riesgos residuales de RetailFlow AI.

El objetivo es proporcionar una demostración pública interactiva con mecanismos de protección proporcionales al alcance del proyecto.

RetailFlow AI no constituye una solución empresarial certificada ni ha sido sometido a una auditoría independiente de seguridad.

Los controles de v1.0.0 cuentan con validación local y evidencia de producción de alcance controlado. SEC-02 quedó cerrado técnicamente dentro del alcance verificado; permanecen las restricciones y riesgos residuales aceptados. El GO condicionado no autoriza uso comercial ni datos sensibles.

## 1. Alcance y principios de seguridad

La estrategia de seguridad prioriza:

- Integridad del catálogo original.
- Validación de entradas.
- Protección de recursos compartidos.
- Control de frecuencia de solicitudes.
- Control persistente del presupuesto de IA.
- Prevención de condiciones de carrera.
- Protección de credenciales.
- Restricción del acceso directo a la base de datos.
- Resiliencia ante fallos externos.
- Transparencia sobre las restricciones de la demo.

La aplicación utiliza datos ficticios y no debe emplearse para almacenar información personal, confidencial o comercial sensible.

### Defensa en profundidad

```mermaid
flowchart TD
    U[Visitante publico] --> P[Proxy de infraestructura]
    P --> A[Servidor ASGI]

    A --> R[Rate limiting]
    R --> V[Validacion de entradas]
    V --> D[Reglas del modo demo]

    D --> S[Servicios de negocio]
    S --> DB[(PostgreSQL)]

    S --> B[Presupuesto persistente de IA]
    B -->|Autorizado| G[Gemini API]
    B -->|Rechazado| F[Fallback]

    G --> C[Validacion de respuesta]
    C -->|Valida| RES[Resultado]
    C -->|Invalida| F
    F --> RES
```

Los controles visuales del frontend complementan las restricciones del backend, pero no constituyen mecanismos de autorización.

## 2. Activos protegidos

| Activo | Objetivo de protección |
|---|---|
| Catálogo original | Integridad y disponibilidad |
| Productos de prueba | Integridad estructural |
| Base de datos | Integridad y acceso restringido |
| API key de Gemini | Confidencialidad |
| Credenciales PostgreSQL | Confidencialidad |
| Presupuesto de IA | Disponibilidad y control de consumo |
| Backend | Disponibilidad operativa |
| Recomendaciones de inventario | Consistencia |
| Configuración de producción | Integridad |
| Repositorio | Integridad y protección de secretos |

## 3. Modelo de amenazas

El modelo considera visitantes anónimos, solicitudes automatizadas, entradas manipuladas, errores de configuración, operaciones concurrentes y fallos de servicios externos.

No se presupone que las solicitudes provengan exclusivamente del frontend oficial.

Cualquier visitante puede interactuar directamente con los endpoints públicos.

### 3.1. Matriz de amenazas, controles y riesgos residuales

| ID | Amenaza | Control principal | Riesgo residual |
|---|---|---|---|
| TH-01 | Modificación del catálogo original | Protección por SKU | Escrituras administrativas |
| TH-02 | Eliminación de productos originales | Restricciones del backend | Escrituras administrativas |
| TH-03 | Reutilización de SKUs reservados | Reserva y unicidad | Cambios fuera de la API |
| TH-04 | Creación masiva de productos | Capacidad máxima | Ocupación del catálogo por visitantes |
| TH-05 | Solicitudes repetidas | SlowAPI | Contadores en memoria y compartidos |
| TH-06 | Consumo excesivo de Gemini | Presupuesto persistente | Agotamiento de cuota compartida |
| TH-07 | Manipulación de proxy headers | Identificación ASGI y configuración Uvicorn | Identidad compartida detrás del proxy |
| TH-08 | Entradas numéricas inválidas | Validación Pydantic | Reglas de negocio no contempladas |
| TH-09 | Actualizaciones con null explícito | Validación PATCH | Escrituras externas |
| TH-10 | Operaciones concurrentes | Advisory lock y UPSERT atómico | Operaciones fuera del mecanismo |
| TH-11 | Exposición de credenciales | Variables de entorno y exclusiones Git | Errores humanos |
| TH-12 | Respuestas generativas inconsistentes | Validación estructural y semántica | Errores textuales |
| TH-13 | Prompt injection | Validaciones y separación de responsabilidades | Manipulación residual |
| TH-14 | Interferencia entre visitantes | Protección del catálogo y límites globales | Ausencia de aislamiento individual |
| TH-15 | Indisponibilidad de servicios externos | Fallback y manejo de errores | Dependencia de infraestructura |
| TH-16 | Dependencias vulnerables | Versionado de dependencias | Ausencia de escaneo continuo |
| TH-17 | Acceso directo no autorizado a PostgreSQL | RLS, revocación de permisos y Data API deshabilitada | Privilegios elevados del rol de conexión |

Los identificadores representan una clasificación documental de amenazas, no vulnerabilidades certificadas.

La matriz no constituye una evaluación cuantitativa de probabilidades e impactos.

### 3.2. Límites de confianza

```mermaid
flowchart LR
    subgraph Publico
        U[Visitantes]
        F[Frontend Vercel]
    end

    subgraph Aplicacion
        A[FastAPI]
        V[Validaciones]
        S[Servicios]
    end

    subgraph ServiciosExternos
        DB[(Supabase PostgreSQL)]
        G[Google Gemini]
    end

    U --> F
    U --> A
    F --> A
    A --> V
    V --> S
    S --> DB
    S --> G
```

Se consideran entradas no confiables:

- Datos proporcionados por visitantes.
- Solicitudes HTTP.
- Encabezados enviados por clientes.
- Estados y validaciones del frontend.
- Respuestas generadas por Gemini.

El backend constituye el punto de aplicación de las reglas de negocio y restricciones de seguridad.

La seguridad y disponibilidad de los servicios externos también dependen de sus respectivos proveedores.

## 4. Seguridad del modo demo público

### 4.1. Configuración objetivo

```env
DEMO_MODE=true
DEMO_MAX_PRODUCTS=50
DEMO_AI_DAILY_LIMIT=10
```

| Control | Configuración |
|---|---|
| Productos originales protegidos | 14 SKUs |
| Capacidad máxima | 50 productos |
| Espacios iniciales disponibles | 36 |
| Presupuesto diario de Gemini | 10 intentos |
| Renovación del presupuesto | 00:00 UTC |
| Autenticación individual | No implementada |
| Aislamiento entre visitantes | No implementado |

Demo Mode está desactivado por defecto y debe habilitarse explícitamente.

Los productos de prueba y el presupuesto de IA son compartidos entre visitantes.

### 4.2. Protección del catálogo original

Los productos originales se definen en:

```text
app/data/seed_products.py
```

La constante `PROTECTED_SKUS` se deriva de `SAMPLE_PRODUCTS`.

Esta fuente centralizada evita mantener listas independientes para inicializar y proteger el catálogo.

| Operación | Producto protegido | Producto de prueba |
|---|---|---|
| Consultar | Permitida | Permitida |
| Editar | Rechazada | Permitida |
| Eliminar | Rechazada | Permitida |
| Reasignar a SKU reservado | Rechazada | Rechazada |

La creación de productos utilizando SKUs reservados también se rechaza.

Todas las operaciones permitidas permanecen sujetas a las validaciones y límites correspondientes.

### 4.3. Respuestas HTTP

| Situación | Código |
|---|---|
| Edición de producto protegido | 403 |
| Eliminación de producto protegido | 403 |
| Creación con SKU reservado | 409 |
| Reasignación a SKU reservado | 409 |
| Conflicto de unicidad | 409 |
| Capacidad máxima alcanzada | 409 |

La interfaz identifica los productos protegidos y deshabilita sus acciones de edición y eliminación.

Las restricciones se aplican igualmente cuando se utiliza directamente la API.

### 4.4. Alcance de la protección

La protección del catálogo se aplica a los endpoints públicos implementados.

Las escrituras SQL directas, los scripts administrativos y otras operaciones externas pueden quedar fuera de estos controles.

No existe una política de inmutabilidad mediante triggers de base de datos.

Demo Mode protege recursos específicos, pero no sustituye un sistema de autenticación y autorización basado en identidad.

## 5. Validación de entradas e integridad

### 5.1. Restricciones de productos

Pydantic valida los datos recibidos por la API.

| Campo | Restricción |
|---|---|
| `name` | Máximo 100 caracteres |
| `sku` | Máximo 50 caracteres |
| `category` | Máximo 50 caracteres |
| `price` | Entre 0 y 999999999.99 |
| `stock` | Entre 0 y 1000000 |
| `minimum_stock` | Entre 0 y 1000000 |

Los precios deben ser valores finitos.

Se rechazan:

- NaN.
- Infinity.
- -Infinity.
- Valores negativos.
- Valores superiores a los límites establecidos.

### 5.2. Actualizaciones parciales

Las operaciones PATCH distinguen entre campos omitidos y campos enviados explícitamente.

| Entrada | Comportamiento |
|---|---|
| Campo omitido | Conserva el valor existente |
| Campo válido | Permite la actualización |
| Campo null explícito | Rechaza la actualización |
| Campo fuera de rango | Rechaza la actualización |

Las solicitudes incompatibles con los esquemas se rechazan mediante HTTP 422.

### 5.3. Integridad de SKU

La unicidad de SKU se protege mediante:

- Comprobaciones previas en la aplicación.
- Restricción de unicidad en la base de datos.
- Manejo de conflictos de integridad.

Ante un `IntegrityError` durante las operaciones correspondientes, se realiza rollback y se devuelve HTTP 409.

La restricción de base de datos constituye la garantía final frente a conflictos concurrentes de unicidad.

### 5.4. Acceso a datos

SQLAlchemy administra las operaciones de persistencia.

Las consultas ORM y el uso de parámetros reducen la necesidad de construir SQL mediante concatenación de entradas proporcionadas por usuarios.

No se afirma inmunidad absoluta frente a vulnerabilidades de inyección SQL.

### 5.5. Restricciones de acceso en Supabase

La base de datos de producción utiliza PostgreSQL administrado mediante Supabase.

El backend establece la conexión mediante SQLAlchemy y psycopg2.

Durante la preparación de v1.0.0 se aplicaron controles adicionales para reducir el riesgo de acceso directo no autorizado a la persistencia.

| Control | Estado |
|---|---|
| Data API de Supabase | Deshabilitada |
| RLS en products | Habilitado |
| FORCE ROW LEVEL SECURITY en products | Deshabilitado |
| Permisos públicos sobre products | Revocados |
| Permisos predeterminados de tablas y secuencias | Restringidos |
| Acceso autorizado mediante postgres | Verificado |
| Protección efectiva de ai_usage | Verificada según alcance en 10.9.8.B y C.3 |

No se configuraron políticas RLS de acceso público para products.

La aplicación conserva su acceso mediante el rol postgres.

Este rol dispone de privilegios elevados y puede quedar fuera de las restricciones de RLS. Por lo tanto, las reglas de negocio del modo demo continúan aplicándose en el backend.

La configuración reduce la exposición directa de la base de datos, pero no sustituye la protección de las credenciales ni la implementación futura de un rol de servicio con privilegios mínimos.

Consultar el Anexo SEC-02 para conocer el hallazgo y las acciones correctivas.

## 6. Protección de capacidad y concurrencia

El límite de productos incluye tanto el catálogo original como los productos de prueba.

Cuando se alcanza `DEMO_MAX_PRODUCTS`, las nuevas creaciones se rechazan mediante HTTP 409.

### 6.1. Condición de carrera

Una comprobación basada únicamente en contar productos antes de insertar puede resultar insuficiente ante solicitudes simultáneas.

Por ejemplo, dos transacciones podrían observar 49 productos e intentar ocupar el último espacio disponible.

### 6.2. Advisory lock transaccional

En PostgreSQL se utiliza:

```sql
SELECT pg_advisory_xact_lock(:lock_id);
```

```mermaid
flowchart TD
    A[Solicitud de creacion] --> L[Adquirir advisory lock]
    L --> C[Consultar cantidad de productos]

    C --> D{Capacidad disponible?}

    D -->|Si| I[Insertar producto]
    D -->|No| R[HTTP 409]

    I --> T[Commit]
    R --> B[Finalizar transaccion]

    T --> F[Liberar lock]
    B --> F
```

El bloqueo serializa las creaciones que respetan el mecanismo.

Se libera automáticamente al finalizar la transacción mediante commit o rollback.

### 6.3. Garantías verificadas

Las pruebas de integración PostgreSQL verificaron:

- Creaciones simultáneas con un espacio disponible.
- Creaciones simultáneas con catálogo completo.
- Conflictos concurrentes de SKU.
- Liberación del bloqueo después de rollback.

### 6.4. Limitaciones

SQLite no utiliza los advisory locks de PostgreSQL.

Las pruebas funcionales realizadas con SQLite no constituyen evidencia equivalente de seguridad concurrente del catálogo.

El límite tampoco representa una restricción global de base de datos aplicable a escrituras administrativas externas.

Consultar [ARCHITECTURE.md](ARCHITECTURE.md) para conocer los detalles transaccionales.

## 7. Rate limiting

RetailFlow AI utiliza SlowAPI para limitar la frecuencia de determinadas operaciones.

### 7.1. Configuración

```env
RATE_LIMIT_WRITE=10/minute
RATE_LIMIT_DELETE=5/minute
RATE_LIMIT_AI=3/minute
```

| Operación | Límite predeterminado |
|---|---|
| POST /products | 10 por minuto |
| PATCH /products/{id} | 10 por minuto |
| DELETE /products/{id} | 5 por minuto |
| POST /ai/analyze-inventory | 3 por minuto |

Los límites corresponden a las operaciones configuradas y no deben interpretarse como una cuota individual garantizada para cada visitante.

Cuando se supera el límite aplicable, la API devuelve HTTP 429.

### 7.2. Encabezados de respuesta

```http
Retry-After
X-RateLimit-Limit
X-RateLimit-Remaining
X-RateLimit-Reset
```

Estos encabezados permiten comunicar información sobre los límites aplicados.

El frontend interpreta `Retry-After` para informar cuándo puede intentarse nuevamente una operación.

### 7.3. Limitaciones

- Los contadores se almacenan en memoria.
- Los contadores se reinician con el proceso.
- No existe almacenamiento distribuido mediante Redis.
- No se garantiza coordinación entre múltiples instancias.
- Los visitantes pueden compartir un mismo contador.
- No constituye una protección completa contra DDoS.
- No establece un presupuesto persistente de consumo de IA.

El presupuesto de Gemini se controla mediante un mecanismo independiente.

## 8. Seguridad de proxy headers

### 8.1. Riesgo identificado

Los encabezados reenviados pueden contener valores proporcionados por clientes no confiables.

Entre ellos:

```http
X-Forwarded-For
X-Real-IP
```

Utilizar directamente estos encabezados como identidad del cliente puede permitir alterar la clave utilizada por un rate limiter.

### 8.2. Control implementado

La nueva implementación obtiene la dirección del cliente mediante:

```python
request.client.host
```

Cuando la información no está disponible, utiliza la identidad de respaldo `unknown`.

La aplicación no interpreta directamente `X-Forwarded-For` ni `X-Real-IP`.

La confiabilidad de la dirección ASGI depende también de la configuración de Uvicorn y de los proxies de infraestructura.

### 8.3. Hallazgo en Render

Durante las verificaciones realizadas contra el backend desplegado, se observó que determinados encabezados manipulados podían modificar la dirección registrada por Uvicorn.

Esto representaba un riesgo para los controles que dependieran de dicha dirección.

### 8.4. Acción correctiva

Se configuró el Start Command de Render:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

La opción evita que Uvicorn utilice proxy headers para modificar la información ASGI del cliente.

### 8.5. Evidencias de retesting

| Escenario | Antes | Después |
|---|---|---|
| Solicitud baseline | PASS | PASS |
| X-Forwarded-For manipulado | FAIL | PASS |
| Cadena X-Forwarded-For manipulada | FAIL | PASS |
| X-Real-IP manipulado | PASS | PASS |

Resultado posterior:

```text
4/4 escenarios satisfactorios
```

Las cuatro solicitudes posteriores registraron la dirección `127.0.0.1` en los logs de Uvicorn.

### 8.6. Interpretación y trade-off

La configuración evitó la manipulación observada de la dirección registrada en los escenarios probados.

Sin embargo, la dirección corresponde al proxy local y no identifica individualmente a cada visitante.

Se priorizó una configuración conservadora que evita confiar indiscriminadamente en encabezados reenviados.

Como consecuencia, varios visitantes pueden compartir los límites de frecuencia asociados al proxy.

### 8.7. Alcance de la evidencia

El retesting se realizó sobre la configuración de Uvicorn del backend desplegado anteriormente.

Los resultados demuestran el comportamiento observado de los logs ante proxy headers manipulados.

No constituyen por sí mismos una validación integral del nuevo rate limiter de v1.0.0.

Se observaron los límites y encabezados dinámicos del limitador en producción. El rechazo HTTP 429 y la recuperación fueron comprobados en un entorno aislado, sin agotar deliberadamente los límites públicos.

## 9. Protección del presupuesto de IA

### 9.1. Objetivo

El rate limiting en memoria no garantiza un límite diario global persistente para el consumo de Gemini.

Demo Mode incorpora un presupuesto independiente:

```env
DEMO_AI_DAILY_LIMIT=10
```

### 9.2. Persistencia y atomicidad

El presupuesto se almacena en la tabla `ai_usage`.

```mermaid
erDiagram
    AI_USAGE {
        date usage_date PK
        integer request_count
    }
```

La reserva utiliza un UPSERT condicional y atómico.

La operación permite incrementar el contador solamente cuando existe presupuesto disponible.

La reserva se confirma en la base de datos antes de invocar Gemini.

Este mecanismo evita superar el límite configurado mediante reservas simultáneas que respeten el servicio de presupuesto.

### 9.3. Política de consumo

| Escenario | Consume presupuesto |
|---|---|
| Generación exitosa | Sí |
| Generación fallida después de reservar | Sí |
| Respuesta generativa inválida | Sí |
| Resultado descartado por el frontend | Sí, si se reservó el intento |
| Presupuesto agotado | No |
| API key ausente | No |
| Inventario sin productos críticos | No |
| Ejecución directa de fallback | No |
| Consulta de estado demo | No |

Los intentos reservados no se reembolsan.

### 9.4. Comportamiento conservador

Si la reserva no puede confirmarse, el servicio no autoriza la generación externa.

Cuando los datos necesarios están disponibles, el análisis continúa mediante fallback.

Un límite configurado en cero deshabilita las nuevas reservas de Gemini mientras Demo Mode permanece activo.

### 9.5. Renovación y persistencia

El presupuesto:

- Es global para la aplicación.
- Se comparte entre visitantes.
- Se contabiliza por fecha UTC.
- Persiste ante reinicios del backend mientras se conserve la base de datos.
- No requiere tareas programadas para renovarse.

El cambio de fecha habilita un nuevo presupuesto diario.

### 9.6. Limitaciones económicas

El presupuesto controla intentos de generación iniciados por la aplicación.

No representa:

- Un límite monetario garantizado.
- Un límite exacto de tokens.
- Un contador de todas las solicitudes internas del SDK.
- Una garantía de disponibilidad individual de Gemini.

Las cuotas y controles de facturación del proveedor continúan siendo necesarios.

## 10. Seguridad de inteligencia artificial

Las respuestas de Gemini se consideran información no confiable hasta ser validadas.

### 10.1. Validación estructural

Los controles incluyen:

- JSON válido.
- Cumplimiento de esquemas Pydantic.
- Campos obligatorios.
- Restricciones de longitud.
- Cantidades no negativas.
- Valores de prioridad permitidos.
- Valores permitidos para el origen de la respuesta.

### 10.2. Validación semántica

El servicio verifica:

- Correspondencia de SKUs con el inventario crítico.
- Ausencia de recomendaciones duplicadas.
- Cobertura de los productos críticos.
- Coincidencia de cantidades sugeridas con las reglas deterministas.

Las respuestas inválidas se descartan y se utiliza el fallback.

### 10.3. Separación de responsabilidades

Gemini no ejecuta operaciones CRUD.

El modelo no dispone de acceso directo a PostgreSQL ni de herramientas para modificar el inventario.

Las cantidades de reposición se calculan mediante reglas deterministas del backend.

La IA aporta contextualización y recomendaciones, sin controlar directamente los datos persistidos.

### 10.4. Riesgo residual de prompt injection

Los campos de texto introducidos por visitantes pueden influir en las respuestas generativas.

Las validaciones estructurales y semánticas reducen determinados riesgos, pero no garantizan que todas las explicaciones textuales sean correctas o estén libres de manipulación.

No se ha realizado una auditoría exhaustiva de seguridad generativa.

### 10.5. Fallback determinista

El fallback permite mantener disponible el análisis ante:

- Ausencia de credenciales.
- Presupuesto agotado.
- Fallos del proveedor.
- Respuestas inválidas.
- Fallos en la reserva del presupuesto.

La respuesta identifica su origen mediante `source`, con valores `gemini` o `fallback`.

Consultar [AI_USAGE.md](AI_USAGE.md) para conocer la estrategia de integración.

## 11. Configuración de CORS

CORS controla determinados accesos realizados desde aplicaciones ejecutadas en navegadores.

### 11.1. Producción

```env
CORS_ORIGINS=https://retailflow-ai-steel.vercel.app
```

La configuración objetivo autoriza explícitamente el dominio estable del frontend.

Las URLs temporales de despliegue de Vercel no están necesariamente autorizadas.

Los orígenes locales y de producción deben mantenerse separados.

### 11.2. Encabezados expuestos

La API configura la exposición de:

```http
Retry-After
X-RateLimit-Limit
X-RateLimit-Remaining
X-RateLimit-Reset
Content-Disposition
```

Esto permite que el frontend interprete los encabezados de rate limiting y obtenga el nombre del archivo durante la descarga de reportes CSV.

### 11.3. Limitación fundamental

CORS no constituye autenticación ni autorización.

Clientes HTTP externos pueden interactuar directamente con los endpoints públicos.

Las restricciones de seguridad deben aplicarse independientemente del origen de la solicitud.

## 12. Gestión de credenciales

### 12.1. Información protegida

- `GEMINI_API_KEY`.
- `DATABASE_URL`.
- Tokens de GitHub.
- Tokens de Render.
- Tokens de Vercel.
- Deploy hooks.

### 12.2. Prácticas de configuración

- Utilizar variables de entorno.
- Excluir archivos con secretos del control de versiones.
- Mantener `.env.example` sin credenciales reales.
- Configurar secretos desde los paneles de los proveedores.
- Evitar credenciales en logs, capturas y documentación.
- Revisar los archivos modificados antes de publicar commits.

### 12.3. Variables del frontend

Las variables con prefijo `VITE_` pueden incorporarse al bundle público.

No deben utilizarse para almacenar secretos.

La URL pública del backend no constituye una credencial:

```env
VITE_API_BASE_URL=https://retailflow-ai-api.onrender.com
```

La API key de Gemini y las credenciales de PostgreSQL deben permanecer exclusivamente en el backend.

### 12.4. Exposición accidental

Eliminar un secreto de un archivo no garantiza su eliminación del historial de Git.

Ante una exposición, la credencial debe revocarse o rotarse.

La limpieza del historial, cuando corresponda, no sustituye la revocación de la credencial.

## 13. Seguridad de comunicaciones

Los servicios públicos utilizan URLs HTTPS.

| Comunicación | Consideración |
|---|---|
| Navegador y Vercel | HTTPS |
| Navegador y Render | HTTPS |
| Backend y Gemini | Comunicación con el proveedor |
| Backend y PostgreSQL | Configuración SSL correspondiente a Supabase |

La conexión PostgreSQL de producción debe cumplir los requisitos SSL del proveedor.

No se ha realizado una auditoría independiente de la configuración TLS de los servicios externos.

El cifrado en tránsito no sustituye la validación de entradas, la autorización ni la protección de credenciales.

## 14. Controles de integridad y resiliencia del frontend

El frontend incorpora mecanismos orientados a reducir errores operativos e inconsistencias de estado.

| Control | Objetivo |
|---|---|
| Identificación de productos protegidos | Comunicar restricciones |
| Acciones deshabilitadas | Evitar operaciones no permitidas desde la interfaz |
| Validaciones de formularios | Detectar entradas inválidas |
| Bloqueo de envíos duplicados | Reducir operaciones repetidas |
| Bloqueo de modales durante solicitudes | Evitar cierres durante operaciones pendientes |
| Identificadores de solicitudes | Evitar sobrescrituras con respuestas antiguas |
| Revisión del inventario | Detectar análisis obsoletos |
| Invalidación después de CRUD | Mantener consistencia del análisis |
| Manejo de HTTP 429 | Comunicar límites de frecuencia |
| Interpretación de Retry-After | Informar recuperación |
| Timeouts HTTP | Limitar el tiempo de espera |

### 14.1. Timeouts

| Operación | Timeout |
|---|---|
| Operaciones generales | 90 segundos |
| Análisis de IA | 120 segundos |

El cliente HTTP utiliza `AbortSignal.timeout()`.

La interfaz presenta mensajes contextualizados ante errores de conexión, respuestas HTTP y timeouts.

### 14.2. Limitaciones

La cancelación de una solicitud desde el navegador no garantiza la interrupción de una operación iniciada en el servidor.

Un timeout durante una escritura no demuestra que la operación haya fallado.

Las referencias de operaciones en curso reducen envíos duplicados desde la interfaz, pero no constituyen una garantía de idempotencia de la API.

La invalidación de análisis protege el estado observado por el cliente, pero no proporciona sincronización en tiempo real entre visitantes.

Los controles del frontend no sustituyen las restricciones del backend.

## 15. Transparencia y privacidad

### 15.1. Estado público del modo demo

El endpoint:

```http
GET /demo/status
```

expone información sobre:

- Activación del modo demo.
- Capacidad máxima del catálogo.
- Cantidad actual de productos.
- SKUs protegidos.
- Presupuesto diario de IA.
- Intentos utilizados y restantes.
- Zona horaria de renovación.

La respuesta utiliza:

```http
Cache-Control: no-store
```

El endpoint no expone credenciales ni confirma la disponibilidad efectiva de una API key de Gemini.

Los valores representan una observación puntual de recursos compartidos.

No constituyen una reserva individual de capacidad o presupuesto.

### 15.2. Datos compartidos

Los productos creados por visitantes pueden ser consultados, modificados o eliminados por otros visitantes, siempre que no pertenezcan al catálogo protegido.

No existe aislamiento individual ni una política automatizada de retención por usuario.

### 15.3. Procesamiento mediante Gemini

Parte de los datos del inventario crítico puede enviarse al proveedor de IA para generar recomendaciones.

No deben introducirse:

- Datos personales.
- Credenciales.
- Información financiera privada.
- Datos de clientes reales.
- Información comercial confidencial.
- Secretos empresariales.

La aplicación está diseñada exclusivamente para datos ficticios de demostración.

## 16. Evidencias de validación

### 16.1. Pruebas automatizadas

La suite automatizada definitiva obtuvo 123/123 pruebas aprobadas, incluyendo 7 pruebas de concurrencia PostgreSQL.

Los módulos directamente relacionados con los controles de seguridad incluyen:

| Módulo | Casos recolectados |
|---|---:|
| `test_demo_mode.py` | 17 |
| `test_demo_status.py` | 9 |
| `test_product_boundaries.py` | 18 |
| `test_rate_limiting.py` | 13 |
| `test_ai_budget.py` | 13 |
| `test_ai_schema_validation.py` | 14 |
| `test_postgres_concurrency.py` | 7 |
| Total de estos módulos | 91 |

Estos casos forman parte de la suite general de 123 pruebas.

La regresión integral definitiva local fue completada con 123/123 pruebas aprobadas.

### 16.2. Concurrencia PostgreSQL

Se verificaron siete escenarios contra una instancia PostgreSQL 16 aislada:

1. Creaciones concurrentes con un espacio disponible.
2. Creaciones concurrentes con catálogo completo.
3. Conflictos concurrentes de SKU.
4. Reservas simultáneas sujetas al presupuesto diario.
5. Creación concurrente del contador diario.
6. Persistencia del presupuesto entre conexiones.
7. Liberación del advisory lock después de rollback.

Resultado de la ejecución de referencia:

```text
7 passed
```

También se verificó la limpieza de los esquemas temporales de testing.

### 16.3. Rate limiting y CORS

La ejecución específica del módulo `test_rate_limiting.py` verificó 13 casos.

Resultado:

```text
13 passed
```

Las verificaciones incluyen:

- Aplicación de límites de frecuencia.
- Respuestas HTTP 429.
- Encabezados de rate limiting.
- Identificación mediante ASGI.
- Encabezados reenviados no confiables.
- Exposición CORS de encabezados de rate limiting.
- Exposición CORS de Content-Disposition.

### 16.4. Infraestructura

El retesting de proxy headers realizado en Render obtuvo:

```text
4/4 escenarios satisfactorios
```

Este resultado corresponde al comportamiento observado de Uvicorn y no a una validación integral del nuevo limitador desplegado.

#### Validaciones de seguridad de Supabase

Durante la preparación del release se verificaron los controles de acceso de la base de datos de producción.

| Validación | Resultado |
|---|---|
| Habilitación de RLS y conectividad | 8/8 PASS |
| Revocación de permisos públicos | 10/10 PASS |
| Restricción de permisos predeterminados | 12/12 PASS |
| Validación de acceso no autorizado | 12/12 PASS |
| **Total** | **42/42 PASS** |

Se confirmó la conservación de los 14 productos originales y la disponibilidad del backend y frontend existentes.

La prueba de permisos predeterminados utilizó una tabla temporal cuya creación fue revertida mediante rollback.

Estos resultados corresponden a controles específicos de infraestructura y no constituyen una validación integral de v1.0.0 en producción.

La verificación de ai_usage se completó después del despliegue en 10.9.8.B y C.3, dentro del alcance evaluado.

### 16.5. Frontend

| Validación | Resultado |
|---|---|
| Pruebas funcionales | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión React Router | 44/44 PASS |
| Total de verificaciones frontend, incluyendo regresiones | 116/116 PASS |
| Production build | PASS |

Las pruebas funcionales incluyen protección visual de productos, restricciones de formularios, prevención de operaciones duplicadas, manejo de errores y descarte de análisis obsoletos.

Las verificaciones responsive se realizaron mediante emulación de resoluciones en el navegador.

Los timeouts se verificaron mediante una simulación controlada de fetch utilizando el cliente HTTP real.

### 16.6. Alcance de los resultados

Los resultados anteriores corresponden a verificaciones locales y pruebas específicas de infraestructura.

No representan:

- Una auditoría independiente.
- Una certificación de seguridad.
- Un porcentaje de cobertura de código.
- Una prueba exhaustiva de penetración.
- Una garantía de ausencia de vulnerabilidades.

Consultar [TESTING.md](TESTING.md) para conocer la estrategia completa.

### 16.7. Evidencia adicional de producción

**Fecha:** 2026-12-04.

| Control | Resultado y alcance |
|---|---|
| Demo Mode | Activo; capacidad 50 y presupuesto diario 10 |
| Catálogo protegido | 14/14 SKUs originales presentes |
| Rechazo de SKU reservado | HTTP 409 sobre producto temporal propio |
| Protección de edición de originales | PASS local; no ejecutada sobre originales en producción |
| Protección de eliminación de originales | PASS local; no ejecutada sobre originales en producción |
| CORS | Origen estable de Vercel autorizado |
| Rate limiting | Límites y encabezados observados en producción |
| QA-19/RL-05 | Prueba aislada 1/1 PASS; 18/18 controles internos |
| Presupuesto IA | Consumo observado de 1/10 a 2/10 |
| Resiliencia IA | Fallback válido; 9/9 recomendaciones |
| Limpieza | Producto temporal propio eliminado y ausencia confirmada |

La evidencia del presupuesto mediante la API no sustituye la inspección de permisos efectivos, RLS ni restricciones de acceso de ai_usage.

Tampoco demuestra por sí sola persistencia ante reinicios del servicio en producción.

Las evidencias específicas de SEC-02 fueron conciliadas en 10.9.8.B y C.3; cierre técnico dentro del alcance evaluado.

La revisión de logs disponible no constituye una auditoría exhaustiva de incidentes ni demuestra ausencia de errores fuera de los intervalos acreditados.

## 17. Respuesta ante incidentes

### 17.1. Exposición de credenciales

1. Identificar la credencial afectada.
2. Revocarla o rotarla.
3. Actualizar las variables de entorno.
4. Revisar el historial de Git.
5. Revisar el uso del proveedor.
6. Verificar el funcionamiento del servicio.

### 17.2. Consumo inesperado de Gemini

1. Consultar `/demo/status`.
2. Revisar la tabla `ai_usage`.
3. Revisar los logs del backend.
4. Consultar el consumo registrado por el proveedor.
5. Evaluar la desactivación temporal de Gemini.

Configuración de contingencia para v1.0.0:

```env
DEMO_MODE=true
DEMO_AI_DAILY_LIMIT=0
```

Esta configuración requiere que la versión desplegada implemente el servicio de presupuesto.

Debe aplicarse mediante el procedimiento de configuración y reinicio o despliegue correspondiente.

El fallback permanece disponible cuando el backend y los datos necesarios funcionan.

Si se requiere impedir el uso de una credencial comprometida, debe revocarse directamente desde el proveedor.

### 17.3. Catálogo sin capacidad

1. Consultar `/demo/status`.
2. Verificar la cantidad total de productos.
3. Identificar productos de prueba.
4. Evaluar una limpieza administrativa controlada.
5. Preservar los productos originales.

No ejecutar eliminaciones masivas sin verificar previamente los datos.

### 17.4. Indisponibilidad del backend

1. Consultar `/health`.
2. Revisar los logs de Render.
3. Verificar el estado de Supabase.
4. Identificar cambios recientes.
5. Evaluar un rollback si corresponde.
6. Ejecutar smoke testing.

Un rollback hacia una versión anterior puede desactivar controles de seguridad introducidos en v1.0.0.

Consultar [RUNBOOK.md](RUNBOOK.md) para conocer los procedimientos operativos.

## 18. Riesgos residuales y decisiones de seguridad

| Decisión | Beneficio | Limitación |
|---|---|---|
| Demo sin autenticación | Acceso inmediato | Sin identidad individual |
| Catálogo compartido | Interacción pública | Interferencia entre visitantes |
| Protección por SKU | Preserva datos originales | No cubre escrituras externas |
| Capacidad máxima | Control de almacenamiento | Puede agotarse |
| SlowAPI en memoria | Simplicidad operativa | No distribuido |
| Proxy headers desactivados | Evita la manipulación observada | Identidad compartida |
| Presupuesto global | Control persistente de IA | Sin cuota individual |
| Reserva sin reembolso | Control conservador | Intentos fallidos contabilizados |
| Fallback determinista | Resiliencia | Menor contextualización |
| Validación semántica | Consistencia de recomendaciones | No verifica todo el texto generado |
| Restricción de acceso directo a PostgreSQL | Reduce la exposición de la persistencia | El backend conserva un rol con privilegios elevados |

Otros riesgos residuales:

- Ausencia de autorización basada en roles.
- Uso del rol postgres para la conexión del backend.
- Ausencia de limpieza automática de productos de prueba.
- Ausencia de auditoría externa de seguridad.
- Ausencia de escaneo continuo de dependencias.
- Ausencia de protección DDoS propia.
- Dependencia de servicios externos.
- Ausencia de garantías de alta disponibilidad.
- Riesgo residual de prompt injection.
- Posibilidad de agotamiento de recursos compartidos.

Estos riesgos deben reevaluarse antes de utilizar el sistema en un entorno comercial con datos reales.

## 19. Checklist de seguridad del release

### 19.1. Validaciones realizadas

- [x] Protección local de los 14 SKUs originales.
- [x] Rechazo de reutilización de SKUs reservados.
- [x] Validación de capacidad del catálogo.
- [x] Validación de límites numéricos.
- [x] Rechazo de precios no finitos.
- [x] Rechazo de null explícito en PATCH.
- [x] Pruebas locales de rate limiting.
- [x] Identificación mediante ASGI.
- [x] Presupuesto persistente de IA.
- [x] Fallback ante presupuesto agotado.
- [x] Validación estructural y semántica de IA.
- [x] Pruebas de concurrencia PostgreSQL.
- [x] Limpieza de esquemas de testing.
- [x] Retesting de proxy headers en Render.
- [x] Visualización local del modo demo.
- [x] Exposición CORS de encabezados.
- [x] Prevención de operaciones duplicadas en frontend.
- [x] Invalidación de análisis obsoletos.
- [x] Manejo de errores y timeouts HTTP.
- [x] Validaciones responsive.
- [x] Compilación frontend exitosa.
- [x] Verificación de conectividad autorizada a Supabase.
- [x] Habilitación de RLS en products.
- [x] Revocación de permisos públicos sobre products.
- [x] Restricción de permisos predeterminados.
- [x] Validación de accesos no autorizados: 42/42 PASS.

### 19.2. Validaciones pendientes

- [ ] Revisión final de archivos modificados.
- [ ] Revisión definitiva de posibles secretos.
- [x] Regresión integral de las 123 pruebas: 123/123 PASS.
- [x] Verificación de datos existentes en producción.
- [x] Verificación de compatibilidad de los datos con los nuevos esquemas.
- [x] Configuración APP_ENV=production: verificada mediante SM-01.
- [x] Configuración DEBUG=false: aplicación confirmada mediante historial por el responsable.
- [x] Activación de Demo Mode en producción: verificada.
- [x] Capacidad máxima configurada en 50: verificada.
- [x] Presupuesto diario configurado en 10: verificado.
- [x] Creación de ai_usage: SQL-01 a SQL-04 aprobados.
- [x] Permisos efectivos de ai_usage: SQL-05 a SQL-09 y RES-01 a RES-03 conciliados.
- [x] RLS en ai_usage: habilitado; SQL-10 y SQL-11 aprobados.
- [x] Presupuesto persistente: SQL-14/15, SM-13 y EXT-04 conciliados según alcance.
- [x] Verificación de CORS en producción. (Origen autorizado observado).
- [x] QA-19 cerrado según alcance: prueba aislada y límites observados en producción; sin provocar HTTP 429 público.
- [x] Protección de originales conciliada: SKUs y rechazo reservado verificados; edición y eliminación cubiertas localmente.
- [x] Verificación del estado público de la demo. (Configuración observada).
- [x] Smoke testing: 20/20 evaluados, 18 aprobados según alcance y 2 restringidos en producción.
- [x] Revisión histórica de logs completada dentro del intervalo acreditado; SM-20 aprobado.
- [x] Verificación y limpieza de productos temporales de testing. (Limitada a productos propios; conciliación final satisfactoria).

## 20. Roadmap de seguridad

### Identidad y acceso

- [ ] Autenticación individual.
- [ ] Autorización basada en roles.
- [ ] Aislamiento de datos por usuario.
- [ ] Permisos administrativos.

### Infraestructura

- [ ] Rate limiting distribuido mediante Redis.
- [ ] Identificación confiable detrás de proxies.
- [ ] Protección adicional contra tráfico abusivo.
- [ ] Observabilidad centralizada.
- [ ] Alertas operativas.

### Persistencia

- [ ] Migraciones versionadas mediante Alembic.
- [ ] Rol de conexión dedicado con privilegios mínimos.
- [ ] Auditoría de operaciones.
- [ ] Limpieza programada de productos de prueba.
- [ ] Procedimientos verificados de backup y restauración.

### Seguridad del desarrollo

- [ ] Escaneo automatizado de dependencias.
- [ ] Secret scanning automatizado.
- [ ] Análisis estático de seguridad.
- [ ] Validaciones de seguridad en CI/CD.
- [ ] Pruebas específicas de prompt injection.
- [ ] Auditorías periódicas.

Estas funcionalidades forman parte del roadmap y no se presentan como implementadas.

## 21. Reporte responsable de vulnerabilidades

Si se identifica una posible vulnerabilidad, se recomienda comunicarla de forma privada al responsable del repositorio.

Repositorio:

https://github.com/LarryJVargas/retailflow-ai

Si GitHub Private Vulnerability Reporting se encuentra habilitado, utilizar dicho mecanismo.

El reporte debería incluir:

- Descripción del problema.
- Componente afectado.
- Condiciones necesarias para reproducirlo.
- Impacto potencial.
- Evidencias sin información sensible.
- Posible recomendación de mitigación.

No publicar credenciales, información privada ni detalles sensibles en issues públicos.

No realizar pruebas destructivas, pruebas de carga no autorizadas ni agotamiento deliberado de recursos sobre la demo pública.

No existe actualmente un programa formal de bug bounty ni un SLA de respuesta.

## 22. Documentación relacionada

- [README](../README.md)
- [Arquitectura del sistema](ARCHITECTURE.md)
- [Integración de inteligencia artificial](AI_USAGE.md)
- [Runbook operativo](RUNBOOK.md)
- [Estrategia de testing](TESTING.md)

## Anexo — SEC-01: Seguridad de dependencias frontend

**Fecha de resolución técnica:** 2026-12-02.

**Estado:** Resuelto y verificado localmente. Despliegue pendiente.

### Hallazgo

La auditoría de dependencias frontend identificó dos vulnerabilidades asociadas al árbol de dependencias de React Router: una de severidad alta y otra moderada.

Los avisos identificados incluyeron:

- GHSA-wrjc-x8rr-h8h6.
- GHSA-337j-9hxr-rhxg.
- GHSA-7m2v-44vx-v55w.
- GHSA-x8j4-g9rr-8j87.

La aplicación utiliza navegación SPA mediante rutas internas conocidas y no implementa renderizado SSR. Estas características reducen determinadas superficies de exposición, pero no justifican mantener dependencias vulnerables.

### Remediación

| Dependencia | Versión anterior | Versión actual |
|---|---|---|
| React Router DOM | 6.30.6 | 7.18.7 |
| React Router | 6.30.6 | 7.18.7 |

Se realizó una actualización controlada, con respaldo preventivo del manifiesto y lockfile, revisión de compatibilidad y validación funcional posterior.

No se utilizó npm audit fix --force.

### Resultados

| Control | Resultado |
|---|---|
| npm ci | PASS |
| Integridad del lockfile | Sin cambios |
| npm audit | 0 vulnerabilidades detectadas |
| npm audit --omit=dev | 0 vulnerabilidades detectadas |
| Regresión de navegación | 17/17 PASS |
| Regresión responsive | 15/15 PASS |
| Smoke testing funcional | 5/5 PASS |
| Validaciones de consola | 7/7 PASS |
| Regresión total | 44/44 PASS |
| Build definitivo | PASS |

### Limitaciones y mantenimiento

Los resultados de npm audit corresponden a los avisos conocidos al momento de la ejecución.

No constituyen una auditoría independiente de seguridad ni garantizan ausencia de vulnerabilidades futuras.

Las dependencias deben revisarse periódicamente y después de incorporar nuevas funcionalidades.

QA-19 dispone de una prueba aislada adicional aprobada y evidencia de límites observados en producción. No se afirma una validación directa de agotamiento de límites públicos.

## Anexo — SEC-02: Seguridad de acceso a Supabase

**Fecha de resolución técnica:** 2026-12-02.

**Estado:** Remediación de products verificada; ai_usage conciliada posteriormente en 10.9.8.B y C.3. Cierre técnico según alcance.

### Hallazgo

Durante la inspección de la base de datos de producción se identificaron permisos excesivos asociados a roles públicos, ausencia de RLS en products y permisos predeterminados permisivos para futuros objetos.

La Data API de Supabase se encontraba deshabilitada.

Una configuración permisiva podría facilitar accesos directos a la persistencia si se habilitaran mecanismos adicionales de acceso, eludiendo las restricciones implementadas en FastAPI.

No se dispone de evidencia de explotación del hallazgo.

### Remediación

| Control | Estado posterior |
|---|---|
| Data API | Deshabilitada |
| RLS en products | Habilitado |
| Permisos públicos sobre products | Revocados |
| Permisos predeterminados de tablas y secuencias | Restringidos |
| Conectividad autorizada | Conservada |

Se verificó que los roles anon y authenticated no disponen de los accesos directos evaluados sobre products.

La configuración de permisos predeterminados se verificó mediante una creación de tabla dentro de una transacción revertida posteriormente.

### Resultados

| Control | Resultado |
|---|---|
| Habilitación de RLS y conectividad | 8/8 PASS |
| Revocación de permisos públicos | 10/10 PASS |
| Restricción de permisos predeterminados | 12/12 PASS |
| Validación de acceso no autorizado | 12/12 PASS |
| Total de verificaciones | 42/42 PASS |
| Conservación del catálogo original | 14/14 |
| Limpieza de tabla de prueba | PASS |
| Disponibilidad del backend | PASS |
| Disponibilidad del frontend | PASS |

### Limitaciones y mantenimiento

El backend utiliza actualmente el rol postgres.

La implementación de un rol de servicio dedicado con privilegios mínimos constituye una mejora futura.

Los permisos predeterminados evaluados corresponden a los objetos creados por el rol postgres dentro del esquema public.

Después del despliegue de v1.0.0 se verificaron la creación de ai_usage, sus permisos efectivos, RLS y el presupuesto persistente mediante 10.9.8.B y C.3.

SEC-02 queda técnicamente cerrado dentro del alcance evaluado tras la conciliación de sus seis criterios residuales.

Los resultados corresponden a los controles evaluados y no constituyen una auditoría independiente de seguridad.

Consultar [TESTING.md](TESTING.md) para conocer las verificaciones realizadas.

## Cierre técnico SEC-02 y aceptación de riesgos — 10.9.8

Fecha: 2026-12-04.

### Cierre de SEC-02

Estado: TECHNICALLY_CLOSED_WITHIN_SCOPE.

Las 42 verificaciones históricas se conservan. La inspección posterior ejecutó 18 controles SQL de solo lectura: 15 PASS, 1 PASS_LIMITED y 2 REVIEW posteriormente conciliados.

| Criterio | Evidencia | Resultado |
|---|---|---|
| SEC02-F01 | Existencia y estructura ai_usage | PASS |
| SEC02-F02 | Permisos efectivos | PASS - SCOPE |
| SEC02-F03 | RLS habilitado | PASS |
| SEC02-F04 | Restricción de accesos no autorizados | PASS - SCOPE |
| SEC02-F05 | Presupuesto persistente | PASS - SCOPE |
| SEC02-F06 | Conectividad autorizada | PASS - SCOPE |

La tabla public.ai_usage contiene usage_date de tipo date como clave primaria y request_count de tipo integer NOT NULL, con CHECK request_count >= 0.

El límite diario se aplica mediante la lógica de reserva atómica, no mediante un CHECK fijo de 10. El valor inicial 0 corresponde al default del ORM, no a un default SQL obligatorio.

PUBLIC no presenta concesiones de tabla o columna identificadas. Los ocho privilegios efectivos evaluados, incluido MAINTAIN, están denegados para anon y authenticated.

RLS está habilitado; FORCE RLS está deshabilitado y no se identificaron políticas públicas. Los roles privilegiados conservan sus capacidades administrativas.

postgres es el rol configurado de conexión, con privilegios elevados y BYPASSRLS. No se consultó directamente una sesión activa de Render.

service_role conserva ocho privilegios de tabla, sin opciones de concesión; tiene NOLOGIN y BYPASSRLS. NOLOGIN no impide por sí solo todos los mecanismos indirectos de acceso.

La inspección estática no identificó referencias privilegiadas en frontend, backend o scripts según los patrones utilizados. El responsable confirmó que no identificó credenciales privilegiadas en Vercel ni claves service_role equivalentes en Render. También confirmó Data API deshabilitada.

La inspección de accesos indirectos fue limitada. No constituye una prueba de penetración exhaustiva ni garantiza ausencia absoluta de exposición de secretos.

La reserva de SM-13 elevó el contador de 1 a 2. PostgreSQL conservó request_count=2 para 2026-12-04 UTC. El responsable confirmó un reinicio natural posterior a SM-13 y anterior a la consulta SQL. El timestamp exacto del reinicio no está incorporado al registro.

No se realizaron nuevas remediaciones de permisos durante el cierre.

### Registro de riesgos aceptados

El responsable aceptó explícitamente los 18 riesgos el 2026-12-04, sin condiciones adicionales a las restricciones propuestas.

Escala cualitativa: probabilidad e impacto de 1 a 5. Severidad = P x I. Bajo 1-4; moderado 5-9; alto 10-16; crítico 17-25.

| ID | Riesgo | Inicial | Mitigación existente | Residual | Decisión |
|---|---|---:|---|---:|---|
| RR-01 | Privilegios postgres | 3x5=15 | TLS, aislamiento de credenciales, Data API deshabilitada | 2x4=8 | ACCEPTED |
| RR-02 | service_role y BYPASSRLS | 3x5=15 | NOLOGIN directo y revisión de credenciales | 2x4=8 | ACCEPTED |
| RR-03 | Cobertura limitada de seguridad | 3x5=15 | Auditoría estática, SQL y dashboards | 2x4=8 | ACCEPTED |
| RR-04 | Rollback anterior incompatible | 3x5=15 | Comparación estática y estrategia compatible | 3x5=15 | CONDITIONAL |
| RR-05 | Indisponibilidad Gemini | 4x4=16 | Fallback determinista y validaciones | 4x2=8 | ACCEPTED |
| RR-06 | Cold starts y latencia | 5x3=15 | Estados de carga y manejo de errores | 4x3=12 | ACCEPTED |
| RR-07 | Rate limiting en memoria | 4x4=16 | Límites por operación y QA-19 | 4x3=12 | ACCEPTED |
| RR-08 | Recursos compartidos | 4x4=16 | Capacidad 50, presupuesto 10 y protección SKU | 4x3=12 | ACCEPTED |
| RR-09 | Sin autenticación individual | 4x4=16 | Demo Mode y restricciones de escritura | 4x3=12 | ACCEPTED |
| RR-10 | Sin migraciones versionadas | 3x5=15 | Esquema verificado y pruebas PostgreSQL | 2x4=8 | ACCEPTED |
| RR-11 | Sin limpieza automática | 4x3=12 | Limpieza controlada y capacidad máxima | 3x3=9 | ACCEPTED |
| RR-12 | Sin monitoreo centralizado | 4x4=16 | Logs, health y procedimientos | 3x3=9 | ACCEPTED |
| RR-13 | Cuotas externas y costos | 4x5=20 | Reserva persistente y fallback | 3x4=12 | ACCEPTED |
| RR-14 | Sin alta disponibilidad | 4x4=16 | Servicios gestionados y plan de recuperación | 3x4=12 | ACCEPTED |
| RR-15 | Prompt injection | 4x4=16 | Validación estructural y semántica | 3x2=6 | ACCEPTED |
| RR-16 | Dependencias | 3x4=12 | Versiones controladas y validaciones | 2x4=8 | ACCEPTED |
| RR-17 | DDoS | 4x4=16 | Límites de aplicación y capacidad | 3x4=12 | ACCEPTED |
| RR-18 | Sin auditoría externa | 3x4=12 | Pruebas internas y SEC-02 | 2x4=8 | ACCEPTED |

Distribución residual: 0 bajos, 10 moderados, 8 altos, 0 críticos. Las puntuaciones son estimaciones cualitativas, no frecuencias medidas.

RR-04 se acepta con la condición de excluir 633d68a como rollback ordinario y utilizar exclusivamente recuperaciones compatibles con los controles de v1.0.0. El riesgo permanece alto; no se realizó un ensayo real.

### Alcance de aceptación

La aceptación se limita a una demostración pública de portfolio con datos ficticios. No autoriza utilizar la aplicación para inventarios comerciales reales, datos sensibles ni aislamiento seguro entre usuarios.

No elimina los riesgos ni sustituye los controles obligatorios. El presupuesto de IA no garantiza un límite monetario.

La implementación de un rol PostgreSQL dedicado con privilegios mínimos permanece como mejora futura, junto con recuperación compatible ensayada, migraciones, monitoreo, rate limiting distribuido y seguridad ampliada.

La aceptación no autoriza commits, merges, rollbacks ni deployments.

## Decisión E.4 — alcance de seguridad

GO condicionado exclusivamente para portfolio con datos ficticios. SEC-02 cerrado técnicamente según alcance; se mantienen los 18 riesgos aceptados (10 moderados, 8 altos), incluido RR-04 condicionado. No constituye auditoría exhaustiva ni aprobación comercial. Aplican GC-01 a GC-12 de TESTING.md.
