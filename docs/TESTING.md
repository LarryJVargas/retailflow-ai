
# Testing & Quality Assurance — RetailFlow AI

**Versión:** 1.0.0
**Estado:** Release en preparación.

## 1. Propósito

Este documento describe la estrategia de aseguramiento de calidad de RetailFlow AI, las técnicas de testing utilizadas, los escenarios automatizados, las verificaciones manuales, los resultados obtenidos y las limitaciones conocidas.

El objetivo es verificar la funcionalidad, integridad, resiliencia, usabilidad y protección de recursos de la aplicación mediante pruebas reproducibles y entornos aislados.

## 2. Resumen ejecutivo

| Indicador | Resultado |
|---|---|
| Pruebas automatizadas aprobadas | 123/123 PASS |
| Módulos de testing automatizado | 12 |
| Pruebas automatizadas no específicas de PostgreSQL | 116/116 PASS |
| Pruebas de concurrencia PostgreSQL | 7/7 PASS |
| Pruebas específicas de rate limiting y CORS | 13/13 PASS |
| Pruebas de validación de esquemas IA | 14/14 PASS |
| Pruebas funcionales manuales frontend | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Verificaciones manuales frontend originales | 59/59 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión de React Router | 44/44 PASS |
| Total de verificaciones manuales frontend | 116/116 PASS |
| Auditoría npm completa | 0 vulnerabilidades detectadas |
| Auditoría npm de producción | 0 vulnerabilidades detectadas |
| Instalación reproducible con npm ci | PASS |
| Retesting de proxy headers en Render | 4/4 PASS |
| Verificaciones de seguridad de Supabase (SEC-02) | 42/42 PASS |
| Compilación frontend definitiva | PASS |
| Limpieza de esquemas PostgreSQL | PASS |
| Regresión automatizada definitiva local | 123/123 PASS |
| Smoke testing de producción v1.0.0 | Ejecutado con alcance controlado y limitaciones documentadas |

Los resultados corresponden a diferentes ejecuciones realizadas durante la preparación del release.

Los resultados parciales no deben sumarse como si correspondieran a una única ejecución automatizada.

Las 42 verificaciones de SEC-02 corresponden a controles específicos de infraestructura y se contabilizan de manera independiente de las 123 pruebas automatizadas y las 116 verificaciones manuales del frontend.

La regresión integral definitiva confirmó la aprobación de las 123 pruebas automatizadas, incluyendo las 7 pruebas de concurrencia PostgreSQL.

La tasa de aprobación de las verificaciones manuales realizadas es del 100%.

Esta tasa no representa cobertura de código ni garantiza ausencia de defectos.

## 3. Objetivos de calidad

La estrategia de testing busca verificar:

- Cumplimiento de las reglas de negocio.
- Integridad de los datos del catálogo.
- Correctitud de los contratos REST.
- Validación de entradas positivas y negativas.
- Manejo adecuado de errores HTTP.
- Protección de productos originales.
- Cumplimiento de los límites del modo demo.
- Resiliencia ante fallos de inteligencia artificial.
- Persistencia del presupuesto diario de IA.
- Comportamiento bajo solicitudes concurrentes.
- Protección frente a encabezados HTTP manipulables.
- Restricción del acceso directo no autorizado a la base de datos.
- Prevención de operaciones duplicadas desde el frontend.
- Consistencia de los resultados de análisis.
- Recuperación ante errores de conexión.
- Comportamiento responsivo de la interfaz.

## 4. Alcance

### 4.1. Incluido

- Backend FastAPI.
- Operaciones CRUD.
- Validaciones Pydantic.
- Servicios de inventario.
- Generación de reportes CSV.
- Integración Gemini mediante mocks.
- Fallback determinista.
- Rate limiting y CORS.
- Protección del catálogo original.
- Capacidad máxima de productos.
- Presupuesto persistente de IA.
- Endpoint de estado demo.
- Integración y concurrencia PostgreSQL.
- Validaciones funcionales manuales del frontend.
- Responsive Testing.
- Manejo de solicitudes obsoletas.
- Timeouts del cliente HTTP.
- Configuración de proxy headers en Render.
- Validación de RLS, permisos efectivos y permisos predeterminados en Supabase.
- Compilación frontend.

### 4.2. Fuera del alcance actual

- Auditorías externas de seguridad.
- Pruebas de penetración exhaustivas.
- Pruebas de carga a gran escala.
- Pruebas de estrés en producción.
- Automatización E2E del navegador.
- Regresión visual automatizada.
- Pruebas sobre dispositivos físicos.
- Auditorías formales de accesibilidad.
- Pruebas de alta disponibilidad.
- Recuperación integral ante desastres.
- Evaluación estadística de la calidad textual de Gemini.
- Medición formal de cobertura de código.
- Certificación de cumplimiento normativo.

## 5. Estrategia de testing

| Técnica | Aplicación |
|---|---|
| Functional Testing | Validación de funcionalidades REST y frontend |
| Integration Testing | Interacción entre API, servicios y persistencia |
| Positive Testing | Operaciones y entradas válidas |
| Negative Testing | Entradas inválidas y operaciones prohibidas |
| Boundary Value Analysis | Límites numéricos, textuales y de capacidad |
| Equivalence Partitioning | Clasificación de entradas y estados |
| Regression Testing | Preservación de funcionalidades existentes |
| Concurrency Testing | Operaciones simultáneas en PostgreSQL |
| Resilience Testing | Fallos del proveedor y errores de conexión |
| Security Testing | Protección de recursos, proxy headers, RLS y permisos PostgreSQL |
| API Testing | Contratos HTTP, respuestas y encabezados |
| Smoke Testing | Disponibilidad de funcionalidades esenciales |
| Responsive Testing | Comportamiento visual en diferentes viewports |
| Exploratory Testing | Identificación de problemas de interacción |

Las pruebas automatizadas se concentran principalmente en el backend.

El frontend se verifica mediante compilación, pruebas manuales y simulaciones controladas del cliente HTTP.

## 6. Herramientas y entornos

### Herramientas

| Herramienta | Propósito |
|---|---|
| Pytest | Pruebas automatizadas |
| FastAPI TestClient | Solicitudes HTTP de prueba |
| HTTPX | Cliente HTTP utilizado en testing |
| unittest.mock | Simulación de servicios externos |
| Pytest monkeypatch | Configuración temporal de dependencias |
| SQLAlchemy | Persistencia y sesiones |
| SQLite | Base funcional aislada |
| PostgreSQL 16 | Integración y concurrencia |
| Supabase SQL Editor | Inspección de esquemas, permisos, RLS y validación de acceso |
| Docker Desktop | Infraestructura descartable |
| Swagger UI | Validación manual de endpoints |
| curl | Verificación HTTP y proxy headers |
| Browser DevTools | Inspección y simulación del navegador |
| TypeScript | Verificación estática de tipos |
| Vite | Compilación frontend |
| Git | Control de cambios |

### Entornos

| Entorno | Propósito |
|---|---|
| SQLite en memoria | Pruebas automatizadas funcionales |
| PostgreSQL aislado mediante Docker | Integración y concurrencia |
| SQLite local independiente | Validaciones manuales frontend |
| Render | Verificación controlada de proxy headers |
| Supabase de producción | Verificación controlada de seguridad e integridad de la persistencia |
| Render, Vercel y Supabase | Smoke testing del release |

Las pruebas automatizadas no deben utilizar la base de datos de producción.

Las verificaciones específicas de infraestructura en Supabase se realizan de manera controlada, preservando los datos existentes y utilizando transacciones revertidas cuando corresponde.

## 7. Arquitectura de testing

```mermaid
flowchart TD
    T[Pytest] --> F[Pruebas funcionales]
    T --> P[Pruebas PostgreSQL]

    F --> C[FastAPI TestClient]
    C --> A[FastAPI]
    A --> D[Dependency Overrides]
    D --> S[(SQLite en memoria)]
    A --> M[Mocks Gemini]

    P --> W[Operaciones concurrentes]
    W --> PG[(PostgreSQL aislado)]
    PG --> CL[Limpieza de esquemas]

    QA[Testing manual] --> UI[Frontend React]
    UI --> API[Backend local]
    API --> DB[(SQLite independiente)]
```

### Aislamiento funcional

El archivo `tests/conftest.py` establece una configuración controlada antes de importar los componentes principales.

La configuración utiliza:

- SQLite en memoria.
- Demo Mode desactivado inicialmente.
- API key de Gemini vacía.
- Debug desactivado.

Las fixtures pueden modificar temporalmente estos valores.

SQLAlchemy utiliza StaticPool para mantener disponible la base SQLite en memoria.

Las fixtures administran la creación y eliminación de tablas, sesiones, cliente HTTP y restauración de dependencias.

FastAPI reemplaza `get_db` mediante `dependency_overrides`.

El engine utilizado durante el lifespan también se reemplaza por el engine de pruebas.

Los contadores de SlowAPI se reinician entre las pruebas correspondientes.

Las llamadas a Gemini se simulan mediante mocks, evitando el consumo de cuotas reales.

## 8. Suite automatizada

### 8.1. Evolución

| Indicador | Cantidad |
|---|---:|
| Suite funcional original | 36 |
| Primera ampliación integral | 103 |
| Suite actual recolectada | 123 |
| Incremento respecto de la suite original | 87 |

La ampliación incorpora controles de seguridad, concurrencia, validación de entradas, presupuesto de IA y contratos de respuesta.

### 8.2. Distribución actual

| Archivo | Casos recolectados |
|---|---:|
| test_ai.py | 11 |
| test_ai_budget.py | 13 |
| test_ai_schema_validation.py | 14 |
| test_config.py | 4 |
| test_demo_mode.py | 17 |
| test_demo_status.py | 9 |
| test_health.py | 1 |
| test_inventory.py | 4 |
| test_postgres_concurrency.py | 7 |
| test_product_boundaries.py | 18 |
| test_products.py | 12 |
| test_rate_limiting.py | 13 |
| **Total** | **123** |

Los archivos se encuentran en el directorio `tests/`.

Las pruebas parametrizadas generan múltiples casos recolectados a partir de una misma función.

### 8.3. Estado de ejecución

La recolección de referencia confirmó:

```text
123 tests collected
```

La regresión integral definitiva fue ejecutada satisfactoriamente: 123/123 pruebas aprobadas, incluyendo 7/7 pruebas de concurrencia PostgreSQL. La ejecución independiente del módulo PostgreSQL también obtuvo 7/7 PASS.

No se considera aprobado un caso únicamente por haber sido recolectado.

## 9. Pruebas funcionales del backend

### 9.1. Health check

Archivo: `tests/test_health.py`.

Cantidad: 1 caso.

Objetivos:

- Verificar disponibilidad de la API.
- Validar la estructura de respuesta.
- Confirmar la identificación de la aplicación.

Resultado esperado: HTTP 200 y estado `ok`.

El health check no constituye una comprobación exhaustiva de todas las dependencias.

### 9.2. Configuración

Archivo: `tests/test_config.py`.

Cantidad: 4 casos.

Se verifica el comportamiento de la configuración y la resolución de URLs de conexión a la base de datos.

Las pruebas utilizan valores ilustrativos y no requieren credenciales reales.

### 9.3. Gestión de productos

Archivo: `tests/test_products.py`.

Cantidad: 12 casos.

Escenarios representativos:

| Escenario | Resultado esperado |
|---|---|
| Crear producto válido | HTTP 201 |
| Consultar catálogo | HTTP 200 |
| Consultar producto existente | HTTP 200 |
| Consultar producto inexistente | HTTP 404 |
| Crear SKU duplicado | HTTP 409 |
| Actualizar producto válido | HTTP 200 |
| Actualizar producto inexistente | HTTP 404 |
| Reasignar SKU duplicado | HTTP 409 |
| Eliminar producto permitido | HTTP 204 |
| Eliminar producto inexistente | HTTP 404 |
| Enviar datos inválidos | HTTP 422 |

Las verificaciones incluyen códigos HTTP y, cuando corresponde, contenido de respuestas y estado persistido.

### 9.4. Inventario y reportes

Archivo: `tests/test_inventory.py`.

Cantidad: 4 casos.

Se verifica la clasificación de productos:

- Saludables.
- Bajo stock.
- Agotados.

También se verifican indicadores agregados y generación de reportes.

Regla de reposición:

```text
suggested_restock = max(minimum_stock - stock, 0)
```

El reporte CSV debe representar información consistente con el inventario.

## 10. Diseño de casos de prueba

### 10.1. Equivalence Partitioning

Ejemplo aplicado al stock:

| Partición | Entrada | Resultado esperado |
|---|---|---|
| Valor negativo | -1 | Rechazado |
| Valor válido | 100 | Aceptado |
| Superior al máximo | 1000001 | Rechazado |
| Tipo incompatible | "abc" | Rechazado |
| Null explícito en PATCH | null | Rechazado |

### 10.2. Boundary Value Analysis

| Campo | Mínimo | Máximo |
|---|---:|---:|
| Precio | 0 | 999999999.99 |
| Stock | 0 | 1000000 |
| Stock mínimo | 0 | 1000000 |

Ejemplos de diseño:

| Campo | Entrada | Resultado esperado |
|---|---:|---|
| Precio | -0.01 | Rechazado |
| Precio | 0 | Aceptado |
| Precio | 999999999.99 | Aceptado |
| Precio | 1000000000 | Rechazado |
| Stock | -1 | Rechazado |
| Stock | 0 | Aceptado |
| Stock | 1000000 | Aceptado |
| Stock | 1000001 | Rechazado |
| Stock mínimo | 1000000 | Aceptado |
| Stock mínimo | 1000001 | Rechazado |

### 10.3. Longitudes máximas

| Campo | Máximo |
|---|---:|
| Nombre | 100 caracteres |
| SKU | 50 caracteres |
| Categoría | 50 caracteres |

Las restricciones se aplican en el backend.

El frontend incorpora validaciones preventivas para mejorar la experiencia de usuario.

### 10.4. Actualizaciones parciales

| Entrada PATCH | Comportamiento |
|---|---|
| Campo omitido | Conserva el valor existente |
| Campo con valor válido | Actualiza el valor |
| Campo con null explícito | Rechaza la solicitud |

Las tablas anteriores representan técnicas de diseño y criterios de aceptación.

No implican que cada combinación corresponda a un caso automatizado independiente.

## 11. Pruebas de valores límite

Archivo: `tests/test_product_boundaries.py`.

Cantidad: 18 casos parametrizados.

| Grupo | Casos |
|---|---:|
| Creación con máximo permitido | 3 |
| Creación por encima del máximo | 3 |
| Actualización con máximo permitido | 3 |
| Actualización por encima del máximo | 3 |
| Creación con precio no finito | 3 |
| Actualización con precio no finito | 3 |
| **Total** | **18** |

Se rechazan precios representados mediante:

- NaN.
- Infinity.
- -Infinity.

Las actualizaciones inválidas deben devolver HTTP 422 y preservar el estado previamente almacenado.

## 12. Pruebas de Demo Mode

Archivo: `tests/test_demo_mode.py`.

Cantidad: 17 casos.

### Configuración de referencia

| Control | Valor |
|---|---:|
| Productos originales protegidos | 14 |
| Capacidad máxima | 50 |
| Presupuesto diario de IA | 10 |

### Escenarios representativos

| ID | Escenario | Resultado esperado |
|---|---|---|
| DEMO-01 | Consultar producto protegido | HTTP 200 |
| DEMO-02 | Editar producto protegido | HTTP 403 |
| DEMO-03 | Eliminar producto protegido | HTTP 403 |
| DEMO-04 | Crear producto con SKU reservado | HTTP 409 |
| DEMO-05 | Reasignar SKU reservado | HTTP 409 |
| DEMO-06 | Crear producto de prueba | HTTP 201 |
| DEMO-07 | Editar producto de prueba | HTTP 200 |
| DEMO-08 | Eliminar producto de prueba | HTTP 204 |
| DEMO-09 | Crear con capacidad disponible | HTTP 201 |
| DEMO-10 | Crear con catálogo completo | HTTP 409 |
| DEMO-11 | Editar original en modo normal | Permitido |
| DEMO-12 | Eliminar original en modo normal | Permitido |
| DEMO-13 | Enviar null explícito en PATCH | HTTP 422 |

Los identificadores representan escenarios agrupados.

Las pruebas parametrizadas amplían la cantidad de casos ejecutados.

Los límites utilizados por las fixtures pueden ser inferiores a los configurados para producción.

## 13. Rate limiting y CORS

Archivo: `tests/test_rate_limiting.py`.

Cantidad: 13 casos.

Resultado de la ejecución específica de referencia: 13/13 PASS.

### Objetivos

- Verificar los límites configurados.
- Comprobar respuestas HTTP 429.
- Validar encabezados de rate limiting.
- Verificar encabezados en respuestas exitosas.
- Comprobar el aislamiento de contadores.
- Verificar identificación mediante ASGI.
- Comprobar comportamiento cuando falta la dirección del cliente.
- Evitar la utilización directa de encabezados reenviados no confiables.
- Verificar exposición CORS de encabezados.

### Límites de referencia

| Operación | Límite |
|---|---|
| Escrituras | 10/minute |
| Eliminaciones | 5/minute |
| Análisis IA | 3/minute |

### Encabezados

```http
Retry-After
X-RateLimit-Limit
X-RateLimit-Remaining
X-RateLimit-Reset
Content-Disposition
```

Los cuatro primeros corresponden al rate limiting.

`Content-Disposition` permite recuperar el nombre del reporte CSV.

### Identificación del cliente

El limitador utiliza:

```python
request.client.host
```

No interpreta directamente `X-Forwarded-For` ni `X-Real-IP`.

Las pruebas verifican que modificar encabezados no confiables no permite obtener automáticamente una identidad diferente.

La confiabilidad de la dirección ASGI también depende de la configuración del servidor y los proxies.

La validación del limitador actualizado en producción permanece pendiente.

## 14. Pruebas de inteligencia artificial

Archivo: `tests/test_ai.py`.

Cantidad: 11 casos.

Las pruebas utilizan mocks para simular el comportamiento de Google Gemini.

| ID | Escenario | Resultado esperado |
|---|---|---|
| AIS-01 | Inventario sin productos críticos | Resultado determinista |
| AIS-02 | Respuesta válida de Gemini | source: gemini |
| AIS-03 | JSON inválido | source: fallback |
| AIS-04 | SKU inexistente | source: fallback |
| AIS-05 | Cantidad sugerida inconsistente | source: fallback |
| AIS-06 | Timeout del proveedor | source: fallback |
| AIS-07 | API key ausente | source: fallback |

### Validación semántica

Las respuestas generadas se contrastan con los datos calculados por el backend.

Se verifica:

- Correspondencia de SKUs.
- Cantidades sugeridas.
- Ausencia de duplicados.
- Cobertura de productos críticos.
- Prioridades permitidas.
- Estructura de respuesta.

El objetivo es impedir que inconsistencias verificables se conviertan en recomendaciones aceptadas.

### Resiliencia

Cuando los datos locales están disponibles, el fallback permite generar recomendaciones sin depender de Gemini.

Las pruebas con mocks no certifican disponibilidad, latencia ni calidad textual del proveedor real.

## 15. Validación de esquemas de IA

Archivo: `tests/test_ai_schema_validation.py`.

Cantidad: 14 casos.

Resultado de la ejecución específica de referencia: 14/14 PASS.

| ID | Escenario | Resultado esperado |
|---|---|---|
| AISCH-01 | SKU vacío | Rechazado |
| AISCH-02 | SKU demasiado largo | Rechazado |
| AISCH-03 | Explicación vacía | Rechazada |
| AISCH-04 | Explicación demasiado larga | Rechazada |
| AISCH-05 | Cantidad negativa | Rechazada |
| AISCH-06 | Prioridad inválida | Rechazada |
| AISCH-07 | Resumen vacío | Rechazado |
| AISCH-08 | Resumen demasiado largo | Rechazado |
| AISCH-09 | Resumen ausente | Rechazado |
| AISCH-10 | Recomendaciones ausentes | Rechazadas |
| AISCH-11 | Longitudes máximas válidas | Aceptadas |
| AISCH-12 | Source gemini | Aceptado |
| AISCH-13 | Source fallback | Aceptado |
| AISCH-14 | Source inválido | Rechazado |

Las restricciones estructurales se complementan con las validaciones semánticas del servicio de IA.

Los esquemas válidos no garantizan por sí solos que una recomendación sea correcta.

## 16. Presupuesto persistente de IA

Archivo: `tests/test_ai_budget.py`.

Cantidad: 13 casos.

| ID | Escenario | Resultado esperado |
|---|---|---|
| BUDGET-01 | Primera reserva del día | Crea contador |
| BUDGET-02 | Reserva adicional | Incrementa contador |
| BUDGET-03 | Presupuesto agotado | Rechaza reserva |
| BUDGET-04 | Límite configurado en cero | No autoriza Gemini |
| BUDGET-05 | Demo Mode desactivado | No consume presupuesto demo |
| BUDGET-06 | Cambio de fecha UTC | Nuevo presupuesto |
| BUDGET-07 | Nueva sesión de base de datos | Consumo persistente |
| BUDGET-08 | Error de base de datos | Reserva rechazada |
| BUDGET-09 | Inventario saludable | No consume presupuesto |
| BUDGET-10 | API key ausente | No consume presupuesto |
| BUDGET-11 | Presupuesto agotado durante análisis | Fallback sin invocar Gemini |
| BUDGET-12 | Intento fallido de Gemini | Consume presupuesto |
| BUDGET-13 | Respuesta válida de Gemini | Consume presupuesto |

Las pruebas utilizan límites reducidos mediante fixtures cuando corresponde.

El presupuesto de referencia es de 10 intentos diarios compartidos.

La reserva se confirma antes de invocar al proveedor.

Los intentos fallidos también consumen presupuesto.

La renovación se realiza según la fecha UTC.

Este mecanismo limita intentos de generación, no representa un límite monetario garantizado.

## 17. Estado del modo demo

Archivo: `tests/test_demo_status.py`.

Cantidad: 9 casos.

Endpoint:

```http
GET /demo/status
```

Objetivos:

- Verificar activación del modo demo.
- Validar configuración pública de restricciones.
- Comprobar ocupación del catálogo.
- Verificar exposición de SKUs protegidos.
- Validar presupuesto diario.
- Comprobar consumo utilizado y restante.
- Verificar comportamiento en modo normal.
- Comprobar encabezados de control de caché.

La respuesta utiliza:

```http
Cache-Control: no-store
```

El estado representa una observación puntual de recursos compartidos.

No constituye una reserva exclusiva.

El endpoint no informa si existe una API key válida de Gemini.

Las restricciones definitivas se aplican en el backend.

## 18. Concurrencia PostgreSQL

Archivo: `tests/test_postgres_concurrency.py`.

Cantidad: 7 casos.

Entorno de referencia: PostgreSQL 16.16 mediante Docker.

### 18.1. Escenarios

| ID | Escenario | Resultado |
|---|---|---|
| PG-01 | Creaciones simultáneas con un espacio disponible | PASS |
| PG-02 | Creaciones simultáneas con catálogo completo | PASS |
| PG-03 | Creación concurrente de SKUs duplicados | PASS |
| PG-04 | Reservas simultáneas de presupuesto | PASS |
| PG-05 | Creación concurrente del contador diario | PASS |
| PG-06 | Consumo entre conexiones independientes | PASS |
| PG-07 | Liberación del advisory lock tras rollback | PASS |

Resultado de referencia:

```text
7 passed
```

### 18.2. Protección de capacidad

La creación de productos utiliza un advisory lock transaccional para serializar la comprobación de capacidad y la inserción.

Ejemplo conceptual:

```mermaid
sequenceDiagram
    participant A as Solicitud A
    participant B as Solicitud B
    participant DB as PostgreSQL

    A->>DB: Adquirir advisory lock
    DB-->>A: Lock adquirido
    B->>DB: Solicitar mismo lock
    Note over B,DB: Espera

    A->>DB: Contar productos
    DB-->>A: 49 productos
    A->>DB: INSERT y COMMIT

    DB-->>B: Lock adquirido
    B->>DB: Contar productos
    DB-->>B: 50 productos

    Note over A: Creacion exitosa
    Note over B: Capacidad agotada
```

### 18.3. Presupuesto concurrente

El UPSERT condicional permite resolver reservas simultáneas sin superar el límite configurado.

```mermaid
flowchart TD
    A[Solicitud A] --> DB[UPSERT atomico]
    B[Solicitud B] --> DB
    DB --> R[Reserva autorizada]
    DB --> X[Reserva rechazada]
    R --> G[Gemini]
    X --> F[Fallback]
```

### 18.4. Limpieza

Las pruebas utilizan esquemas temporales independientes.

Consulta de verificación:

```sql
SELECT schema_name
FROM information_schema.schemata
WHERE schema_name LIKE 'test_%';
```

Resultado observado:

```text
(0 rows)
```

SQLite no reproduce los advisory locks específicos de PostgreSQL.

Los resultados aportan evidencia sobre los escenarios concurrentes ejecutados, no sobre cualquier nivel de carga o infraestructura.

## 19. Seguridad de proxy headers

### 19.1. Hallazgo inicial

Se realizaron cuatro solicitudes de solo lectura contra `/health` en Render.

| Escenario | Resultado inicial |
|---|---|
| Baseline | PASS |
| X-Forwarded-For manipulado | FAIL |
| Cadena X-Forwarded-For manipulada | FAIL |
| X-Real-IP manipulado | PASS |

Las cuatro solicitudes devolvieron HTTP 200.

Sin embargo, los logs mostraron que determinados encabezados podían modificar la dirección registrada por Uvicorn.

El código HTTP por sí solo no era suficiente para validar este comportamiento.

### 19.2. Acción correctiva

Se modificó el Start Command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

### 19.3. Retesting

| Escenario | Dirección observada | Resultado |
|---|---|---|
| Baseline | 127.0.0.1 | PASS |
| X-Forwarded-For manipulado | 127.0.0.1 | PASS |
| Cadena X-Forwarded-For manipulada | 127.0.0.1 | PASS |
| X-Real-IP manipulado | 127.0.0.1 | PASS |

Resultado: 4/4 escenarios satisfactorios.

### 19.4. Interpretación

El retesting confirma que los encabezados utilizados no modificaron la dirección registrada por Uvicorn en los escenarios evaluados.

No confirma que el nuevo limitador de v1.0.0 esté desplegado en producción.

La dirección observada corresponde al proxy local.

Diferentes visitantes pueden compartir los contadores de rate limiting.

Esta limitación constituye una decisión conservadora documentada.

Consultar [SECURITY.md](SECURITY.md).

## 20. Functional Testing del frontend

### 20.1. Entorno

- Backend FastAPI local.
- Frontend React mediante Vite.
- Base SQLite independiente.
- Demo Mode activo.
- Catálogo inicial de 14 productos.
- Capacidad máxima de 50 productos.
- Presupuesto diario de 10 intentos.
- Gemini deshabilitado para verificar fallback sin consumir cuota.
- Browser DevTools para inspección y simulación.

### 20.2. Matriz de ejecución

| ID | Escenario | Resultado |
|---|---|---|
| FE-TC-01 | Visualización del dashboard | PASS |
| FE-TC-02 | Visualización de Demo Mode | PASS |
| FE-TC-03 | Indicadores de capacidad y presupuesto | PASS |
| FE-TC-04 | Navegación y recarga de rutas | PASS |
| FE-TC-05 | Protección de acciones sobre productos originales | PASS |
| FE-TC-06 | Creación de producto de prueba | PASS |
| FE-TC-07 | Rechazo de SKU reservado normalizado | PASS |
| FE-TC-08 | Validación de entradas numéricas | PASS |
| FE-TC-09 | Validación de longitudes de texto | PASS |
| FE-TC-10 | Edición de producto de prueba | PASS |
| FE-TC-11 | Eliminación y cancelación | PASS |
| FE-TC-12 | Prevención de envíos duplicados | PASS |
| FE-TC-13 | Bloqueo de modales durante operaciones | PASS |
| FE-TC-14 | Invalidación de análisis después de CRUD | PASS |
| FE-TC-15 | Invalidación de análisis al actualizar datos | PASS |
| FE-TC-16 | Descarte de respuestas de IA obsoletas | PASS |
| FE-TC-17 | Análisis determinista fallback | PASS |
| FE-TC-18 | Presupuesto sin consumo cuando Gemini está deshabilitado | PASS |
| FE-TC-19 | Manejo de HTTP 429 y Retry-After | PASS |
| FE-TC-20 | Descarga CSV y nombre de archivo | PASS |
| FE-TC-21 | Error de conexión y recuperación | PASS |

Resultado: 21/21 PASS.

### 20.3. Escenarios destacados

#### FE-TC-12 — Prevención de operaciones duplicadas

Objetivo: evitar solicitudes duplicadas por interacciones repetidas durante una operación.

Resultado esperado:

- El formulario bloquea envíos adicionales mientras existe una solicitud activa.
- No se crean registros duplicados por doble clic.
- Los controles reflejan el estado de carga.

Resultado observado: PASS.

#### FE-TC-13 — Protección de modales

Objetivo: evitar cierres accidentales durante operaciones de escritura.

Se verificó el bloqueo de acciones de cierre durante operaciones activas de edición y eliminación.

Resultado observado: PASS.

#### FE-TC-16 — Respuestas obsoletas

Objetivo: impedir que un análisis iniciado antes de una modificación del inventario se presente como resultado vigente.

Se utilizaron condiciones de red controladas y modificaciones posteriores del inventario.

La respuesta obsoleta fue descartada.

Resultado observado: PASS.

El descarte de una respuesta no implica cancelación de la operación del servidor ni devolución del presupuesto reservado.

#### FE-TC-17 — Fallback

Objetivo: verificar que el análisis funciona sin Gemini.

Se comprobó la identificación de productos críticos y la consistencia de las cantidades sugeridas.

Resultado observado: PASS.

#### FE-TC-19 — Rate limiting

Objetivo: verificar el comportamiento de la interfaz ante HTTP 429.

Con un límite de tres análisis por minuto, se comprobó el rechazo de una solicitud adicional, la comunicación del error y la recuperación posterior.

Resultado observado: PASS.

#### FE-TC-21 — Recuperación de conexión

Objetivo: verificar el manejo de indisponibilidad de red.

Se utilizó la simulación Offline de Browser DevTools y posteriormente se restableció la conexión.

Resultado observado: PASS.

## 21. Responsive Testing

### 21.1. Viewports

| Dispositivo emulado | Resolución |
|---|---|
| Desktop | 1280 × 800 |
| Tablet | 768 × 1024 |
| Mobile | 375 × 812 |

Las pruebas se realizaron mediante emulación en navegador.

No representan validaciones sobre dispositivos físicos.

### 21.2. Matriz de ejecución

| ID | Componente | Desktop | Tablet | Mobile |
|---|---|---|---|---|
| RT-01 | Navegación | PASS | PASS | PASS |
| RT-02 | Header | PASS | PASS | PASS |
| RT-03 | Demo Banner | PASS | PASS | PASS |
| RT-04 | Dashboard | PASS | PASS | PASS |
| RT-05 | Catálogo | PASS | PASS | PASS |
| RT-06 | Búsqueda y filtros | PASS | PASS | PASS |
| RT-07 | Formulario de producto | PASS | PASS | PASS |
| RT-08 | Modal de eliminación | PASS | PASS | PASS |
| RT-09 | Inventario crítico | PASS | PASS | PASS |
| RT-10 | Análisis IA | PASS | PASS | PASS |
| RT-11 | Notificaciones | PASS | PASS | PASS |
| RT-12 | Layout general | PASS | PASS | PASS |

### 21.3. Resultados

| Viewport | Verificaciones | Aprobadas |
|---|---:|---:|
| Desktop | 12 | 12 |
| Tablet | 12 | 12 |
| Mobile | 12 | 12 |
| **Total** | **36** | **36** |

Se evaluaron legibilidad, navegación, distribución de componentes, formularios, tablas, controles y desbordamiento horizontal.

No existe actualmente una suite automatizada de regresión visual.

## 22. Timeout Testing

### FE-TC-22 — Límites de espera del cliente HTTP

Objetivo: verificar que el cliente HTTP aplica los límites de espera configurados y proporciona un mensaje de error adecuado.

Archivo evaluado:

```text
frontend/src/services/api.ts
```

Configuración:

| Operación | Timeout |
|---|---:|
| Solicitudes generales | 90000 ms |
| Análisis de IA | 120000 ms |

### Procedimiento

Se importó el módulo real del cliente HTTP desde Browser DevTools.

La función `window.fetch` fue reemplazada temporalmente por una simulación que permanece pendiente hasta que la señal de abortado se activa.

Se ejecutaron las operaciones `getProducts()` y `analyzeInventory()`.

Se verificaron:

- Activación del timeout configurado.
- Error de tipo TimeoutError.
- Tiempo transcurrido.
- Mensaje de error correspondiente.
- Restauración de la función fetch original.

### Resultados observados

| ID | Timeout esperado | Tiempo observado | Resultado |
|---|---:|---:|---|
| FE-TC-22A | 90000 ms | 90002 ms | PASS |
| FE-TC-22B | 120000 ms | 120008 ms | PASS |

Tolerancia utilizada: 3000 ms.

Resultado: 2/2 verificaciones satisfactorias.

La función fetch original fue restaurada al finalizar.

### Limitaciones

La simulación verifica el comportamiento del cliente HTTP real ante una solicitud que no completa su respuesta.

No constituye una prueba de latencia real de Render o Gemini.

Tampoco demuestra que el servidor cancele una operación cuando el cliente deja de esperar.

Una escritura puede completarse en el servidor aunque el frontend reciba un timeout.

## 23. Resumen de verificaciones frontend

| Categoría | Verificaciones | PASS | FAIL |
|---|---:|---:|---:|
| Functional Testing | 21 | 21 | 0 |
| Responsive Testing | 36 | 36 | 0 |
| Timeout Testing | 2 | 2 | 0 |
| Subtotal de verificaciones originales | 59 | 59 | 0 |
| Regresión QA-18A | 13 | 13 | 0 |
| Regresión de navegación React Router | 17 | 17 | 0 |
| Regresión responsive React Router | 15 | 15 | 0 |
| Smoke testing posterior a la migración | 5 | 5 | 0 |
| Validación de consola | 7 | 7 | 0 |
| **Total acumulado** | **116** | **116** | **0** |

FE-TC-22 representa un caso de prueba con dos verificaciones independientes.

La ejecución original contiene 59 verificaciones manuales. Las regresiones posteriores elevan el total acumulado a 116 verificaciones satisfactorias. Este total incluye retesting y no representa necesariamente 116 casos funcionales únicos.

Los resultados corresponden al entorno local utilizado durante la preparación de v1.0.0.

La revisión de consola fue completada en los entornos de desarrollo y build compilado, con 7/7 verificaciones aprobadas y sin errores inesperados en los escenarios evaluados.

## 24. Compilación frontend

Comando:

```bash
npm run build
```

Resultado de referencia:

| Indicador | Resultado |
|---|---|
| Vite | 6.4.6 |
| Módulos transformados | 1606 |
| Tiempo de compilación | 14.67 s |
| JavaScript | 218.10 kB |
| JavaScript gzip | 65.85 kB |
| CSS | 28.38 kB |
| CSS gzip | 5.70 kB |
| HTML | 0.55 kB |
| HTML gzip | 0.37 kB |
| Resultado | PASS |

También se verificó la visualización de la versión v1.0.0 en la interfaz.

La compilación permite detectar problemas de tipos y empaquetado.

No sustituye las pruebas funcionales ni las pruebas E2E del navegador.

### 24.1. Compilación definitiva del release

La compilación definitiva se ejecutó después de actualizar React Router DOM a 7.18.7 y verificar una instalación limpia mediante npm ci.

| Indicador | Resultado observado |
|---|---|
| Fecha | 2026-12-02 |
| Node.js | 24.12.0 |
| npm | 11.6.2 |
| React | 18.3.1 |
| React Router DOM | 7.18.7 |
| React Router | 7.18.7 |
| Vite | 6.4.6 |
| Módulos transformados | 1614 |
| Tiempo de compilación | 2.77 s |
| JavaScript | 245.71 kB |
| JavaScript gzip | 75.74 kB |
| CSS | 28.38 kB |
| CSS gzip | 5.70 kB |
| HTML | 0.55 kB |
| HTML gzip | 0.36 kB |
| Artefactos generados | 3 |
| Verificación TypeScript | PASS |
| Build de producción | PASS |
| Integridad SHA-256 del lockfile tras npm ci | Sin cambios |
| Auditoría npm completa | 0 vulnerabilidades detectadas |
| Auditoría npm de producción | 0 vulnerabilidades detectadas |

La compilación utilizó la URL pública de la API de Render mediante VITE_API_BASE_URL.

El tiempo registrado corresponde a una ejecución concreta y no constituye una medición comparativa del rendimiento de la aplicación.

El build local no implica que los cambios hayan sido desplegados en Vercel.

## 25. Matriz de trazabilidad

| Requisito | Área | Evidencia |
|---|---|---|
| RF-01 Gestión de productos | CRUD | test_products.py |
| RF-02 Unicidad de SKU | Integridad | Products y PostgreSQL |
| RF-03 Clasificación de inventario | Inventory | test_inventory.py |
| RF-04 Reportes CSV | Reporting | Inventory y FE-TC-20 |
| RF-05 Análisis inteligente | AI Service | test_ai.py |
| RF-06 Fallback determinista | Resilience | AI y FE-TC-17 |
| RF-07 Protección del catálogo | Demo Mode | Demo y FE-TC-05 |
| RF-08 Capacidad máxima | Demo Mode | Demo y PostgreSQL |
| RF-09 Validaciones numéricas | Boundary Testing | Product boundaries |
| RF-10 Rate limiting | API Security | Rate limiting y FE-TC-19 |
| RF-11 Presupuesto persistente | AI Budget | AI budget y PostgreSQL |
| RF-12 Estado público de demo | API Testing | Demo status y FE-TC-03 |
| RF-13 Concurrencia | Integration | PostgreSQL concurrency |
| RF-14 Proxy headers | Security | Retesting en Render |
| RF-15 Interfaz responsiva | Responsive | RT-01 a RT-12 |
| RF-16 Navegación SPA | Functional | FE-TC-04 |
| RF-17 Validación de esquemas IA | API Contract | AI schema validation |
| RF-18 Prevención de duplicados | Functional | FE-TC-12 |
| RF-19 Protección de modales | Functional | FE-TC-13 |
| RF-20 Consistencia de análisis | Functional | FE-TC-14 a FE-TC-16 |
| RF-21 Recuperación de conexión | Resilience | FE-TC-21 |
| RF-22 Timeouts HTTP | Resilience | FE-TC-22A/B |
| RF-23 Exposición de encabezados | CORS | test_rate_limiting.py |
| RF-24 Restricción del acceso directo a PostgreSQL | Infrastructure Security | SEC-02 y validaciones de Supabase |

La matriz relaciona requisitos con áreas de verificación.

No representa una medición automatizada de cobertura de requisitos.

## 26. Registro de hallazgos técnicos

| ID | Hallazgo | Acción correctiva | Estado |
|---|---|---|---|
| QA-01 | Modificación de productos originales | Protección por SKU | Verificado localmente |
| QA-02 | Sobreocupación concurrente del catálogo | Advisory lock | Verificado |
| QA-03 | Consumo no limitado de Gemini | Presupuesto persistente | Verificado |
| QA-04 | Valores numéricos fuera de rango | Validaciones Pydantic | Verificado |
| QA-05 | Null explícito en PATCH | Validación de campos | Verificado |
| QA-06 | Confianza en encabezados manipulables | Identificación ASGI | Verificado localmente |
| QA-07 | Manipulación de dirección en Render | Desactivación de proxy headers | Retesting PASS |
| QA-08 | Contadores compartidos entre visitantes | Configuración conservadora | Riesgo aceptado |
| QA-09 | Recarga incorrecta de rutas | Routing SPA | Verificado |
| QA-10 | Riesgo de envíos duplicados | Guardas de operaciones activas | Verificado |
| QA-11 | Cierre de modales durante escrituras | Bloqueo temporal de cierre | Verificado |
| QA-12 | Análisis desactualizado tras CRUD | Invalidación por revisión | Verificado |
| QA-13 | Respuestas de IA obsoletas | Descarte de resultados anteriores | Verificado |
| QA-14 | Solicitudes sin espera acotada | Timeouts HTTP | Verificado mediante simulación |
| QA-15 | Encabezados no accesibles desde frontend | Exposición CORS | Verificado |
| QA-16 | Riesgo de respuestas IA estructuralmente inválidas | Validaciones de esquemas | Verificado |
| QA-17 | Versión anterior visible en interfaz | Actualización a v1.0.0 | Verificado |

Los identificadores agrupan hallazgos y acciones preventivas documentadas durante el desarrollo.

No constituyen un historial completo de defectos registrados en una herramienta externa.

### Estado final de observaciones

| ID | Observación | Estado |
|---|---|---|
| AI-01 | Formato de indentación de genai.Client() | Cerrado |
| AI-02 | Ajuste de explicación HIGH para incluir exactamente el 50% del stock mínimo | Cerrado |
| QA-18A | Campos de formulario sin id o name | Cerrado: 13/13 PASS |
| QA-18B | Advertencia v7_startTransition | Cerrado |
| QA-18C | Advertencia v7_relativeSplatPath | Cerrado |
| SEC-01 | Vulnerabilidades detectadas en React Router | Resuelto localmente: 0 vulnerabilidades y 44/44 verificaciones PASS |
| SEC-02 | Permisos excesivos y ausencia de RLS en products | Remediación de products: 42/42 PASS; ai_usage conciliada posteriormente en 10.9.8.B y C.3; cierre técnico según alcance |
| QA-19 | Validación del nuevo rate limiter en producción | PASS con alcance limitado: prueba aislada aprobada y límites observados en producción; sin provocar HTTP 429 público |

AI-01, AI-02, QA-18A, QA-18B y QA-18C fueron resueltos y verificados localmente. SEC-01 fue resuelto técnicamente mediante la actualización de dependencias. SEC-02 fue remediado y verificado para products; los controles posteriores de ai_usage se conciliaron en 10.9.8.B y C.3. QA-19 cuenta con validación aislada adicional y evidencia de encabezados y límites observados en producción, sin provocar deliberadamente HTTP 429 en la infraestructura pública.

### Regresión de dependencias — SEC-01

Durante la preparación de v1.0.0, npm audit identificó dos vulnerabilidades en el árbol de dependencias relacionado con React Router: una de severidad alta y otra moderada.

Se realizó una actualización controlada de React Router DOM 6.30.6 a 7.18.7, sin utilizar npm audit fix --force.

La aplicación conservó React 18.3.1 y no requirió modificaciones adicionales en sus componentes de navegación para completar la migración.

#### Resultados de regresión

| Identificador | Área | Resultado |
|---|---|---|
| RR-01 a RR-05 | Navegación principal y estado activo | 5/5 PASS |
| RR-06 a RR-08 | Acceso directo mediante URL | 3/3 PASS |
| RR-09 a RR-11 | Persistencia de rutas tras recarga | 3/3 PASS |
| RR-12 a RR-13 | Historial del navegador | 2/2 PASS |
| RR-14 a RR-15 | Ruta desconocida y trailing slash | 2/2 PASS |
| RR-16 a RR-17 | Navegación contextual | 2/2 PASS |
| RR-18 a RR-22 | Responsive en tres viewports | 15/15 PASS |
| RR-23 a RR-24 y QA-18 | Validaciones de consola | 7/7 PASS |
| RR-25 a RR-29 | Smoke testing funcional | 5/5 PASS |
| **Total** | **Regresión posterior a la migración** | **44/44 PASS** |

Los viewports utilizados fueron desktop 1280 x 800, tablet 768 x 1024 y mobile 375 x 812.

Las verificaciones de consola se realizaron tanto sobre el build compilado como sobre el entorno de desarrollo.

#### Validaciones adicionales

- Instalación limpia mediante npm ci.
- Conservación del hash SHA-256 del package-lock.json.
- Confirmación de React Router y React Router DOM 7.18.7.
- Auditoría completa sin vulnerabilidades detectadas.
- Auditoría de dependencias de producción sin vulnerabilidades detectadas.
- Compilación definitiva de TypeScript y Vite satisfactoria.

La auditoría representa el estado de las dependencias conocidas al momento de la ejecución. No garantiza ausencia absoluta de vulnerabilidades.

Las pruebas responsive se realizaron mediante emulación de navegador y no sobre dispositivos físicos.

### Seguridad de infraestructura — SEC-02

**Fecha de ejecución:** 2026-12-02.

**Entorno:** Supabase de producción y servicios existentes en Render y Vercel.

**Estado:** Remediación de products verificada; ai_usage conciliada posteriormente. SEC-02 cerrado técnicamente según alcance.

#### Objetivo

Verificar que los mecanismos de acceso directo a PostgreSQL no permitan eludir las restricciones de negocio implementadas en FastAPI mediante los roles públicos evaluados.

También se busca conservar la conectividad autorizada del backend y la integridad del catálogo existente.

#### Resultados de ejecución

| Identificador | Área de verificación | Ejecutadas | PASS | FAIL |
|---|---|---:|---:|---:|
| SEC-02-A | Habilitación de RLS y conectividad | 8 | 8 | 0 |
| SEC-02-B | Revocación de permisos públicos | 10 | 10 | 0 |
| SEC-02-C | Restricción de permisos predeterminados | 12 | 12 | 0 |
| SEC-02-D | Validación de acceso no autorizado | 12 | 12 | 0 |
| **Total** | **Seguridad de infraestructura** | **42** | **42** | **0** |

#### Controles verificados

- Data API de Supabase deshabilitada.
- RLS habilitado en products.
- FORCE ROW LEVEL SECURITY deshabilitado en products.
- Ausencia de políticas RLS de acceso público en products.
- Revocación de los permisos públicos evaluados.
- Restricción de permisos predeterminados de tablas y secuencias.
- Conservación del acceso autorizado mediante el rol postgres.
- Conservación de los 14 productos originales.
- Disponibilidad del backend existente.
- Disponibilidad del frontend existente.
- Limpieza de la tabla utilizada para verificar permisos predeterminados mediante rollback.

#### Interpretación de resultados

Las verificaciones aportan evidencia de que los controles evaluados restringen el acceso directo no autorizado a products sin interrumpir la aplicación existente.

Los permisos predeterminados evaluados corresponden a los objetos creados por postgres dentro del esquema public.

La tasa de aprobación de esta ejecución fue del 100%.

Las 42 verificaciones corresponden a infraestructura y no forman parte de la suite automatizada de Pytest ni de las verificaciones manuales del frontend.

#### Verificaciones pendientes

Después del despliegue de v1.0.0:

- Confirmar la creación de ai_usage.
- Inspeccionar sus permisos efectivos.
- Habilitar y verificar RLS en ai_usage.
- Confirmar la restricción de accesos no autorizados.
- Verificar la persistencia del presupuesto diario de IA.
- Confirmar que el backend conserva su acceso autorizado.

#### Limitaciones

El backend utiliza actualmente el rol postgres, que dispone de privilegios elevados.

La implementación de un rol de servicio dedicado con privilegios mínimos permanece como mejora futura.

Las verificaciones no constituyen una prueba de penetración exhaustiva ni una auditoría independiente de seguridad.

La disponibilidad de los servicios existentes no implica que v1.0.0 haya sido desplegado o validado en producción.

Consultar [SECURITY.md](SECURITY.md) para conocer el hallazgo, la remediación y los riesgos residuales.

## 27. Ejecución reproducible

### 27.1. Preparación

Desde la raíz del proyecto, en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

### 27.2. Recolección

```bash
python -m pytest --collect-only -q
```

Resultado de referencia:

```text
123 tests collected
```

### 27.3. Suite funcional

```bash
python -m pytest -v --tb=short
```

Sin `TEST_POSTGRES_URL`, las siete pruebas PostgreSQL se omiten.

Para la suite actual, el resultado esperado sin PostgreSQL, si todas las demás pruebas aprueban, es:

```text
116 passed, 7 skipped
```

Este resultado es un criterio esperado, no una ejecución definitiva observada.

### 27.4. Pruebas específicas

```bash
python -m pytest tests/test_demo_mode.py -v
python -m pytest tests/test_product_boundaries.py -v
python -m pytest tests/test_rate_limiting.py -v
python -m pytest tests/test_ai.py -v
python -m pytest tests/test_ai_budget.py -v
python -m pytest tests/test_ai_schema_validation.py -v
python -m pytest tests/test_demo_status.py -v
```

### 27.5. PostgreSQL aislado

Iniciar el contenedor de pruebas existente:

```powershell
docker start retailflow-postgres-test
```

Verificar disponibilidad:

```powershell
docker exec retailflow-postgres-test pg_isready -U retailflow_test -d retailflow_test
```

Configurar la conexión descartable:

```powershell
$env:TEST_POSTGRES_URL = "postgresql+psycopg2://retailflow_test:retailflow_test_local@127.0.0.1:5433/retailflow_test"
```

Las credenciales anteriores corresponden exclusivamente al entorno local de pruebas.

Nunca utilizar credenciales de producción.

Ejecutar:

```bash
python -m pytest tests/test_postgres_concurrency.py -v --tb=short
```

Resultado de referencia:

```text
7 passed
```

### 27.6. Regresión integral

Con PostgreSQL disponible y la variable de testing configurada:

```bash
python -m pytest -v --tb=short
```

Criterio de aceptación esperado:

```text
123 passed
```

Estado: ejecución definitiva completada. Resultado observado: 123 passed.

### 27.7. Limpieza

```powershell
docker exec retailflow-postgres-test psql -U retailflow_test -d retailflow_test -c "SELECT schema_name FROM information_schema.schemata WHERE schema_name LIKE 'test_%';"
```

Resultado esperado:

```text
(0 rows)
```

Finalizar:

```powershell
Remove-Item Env:TEST_POSTGRES_URL -ErrorAction SilentlyContinue
docker stop retailflow-postgres-test
```

Consultar [RUNBOOK.md](RUNBOOK.md) para conocer el procedimiento completo de creación, configuración y mantenimiento del entorno.

### 27.8. Frontend

Desde el directorio `frontend`:

```bash
npm ci
npm run build
```

Para validaciones manuales:

```bash
npm run dev
```

Utilizar el backend local aislado descrito en el Runbook.

## 28. Smoke testing de producción

Registro histórico de la ejecución inicial. La matriz conciliada y el resultado vigente de SM-20 figuran en el registro final de Quality Gate.

Los siguientes escenarios corresponden al release v1.0.0. Los resultados distinguen evidencia directa de producción, validación aislada y limitaciones justificadas.

| ID | Validación | Estado |
|---|---|---|
| SM-01 | Health check | PASS: HTTP 200, entorno production |
| SM-02 | Swagger UI | PASS: documentación y OpenAPI disponibles |
| SM-03 | Dashboard | PASS: disponible |
| SM-04 | Catálogo | PASS: catálogo accesible |
| SM-05 | Inventario crítico | PASS: 5 productos con stock bajo y 4 agotados |
| SM-06 | Estado y configuración demo | PASS: capacidad 50, presupuesto 10, 14 SKUs protegidos |
| SM-07 | Creación de producto de prueba | PASS: HTTP 201 |
| SM-08 | Edición de producto de prueba | PASS: HTTP 200 |
| SM-09 | Eliminación de producto de prueba | PASS: HTTP 204 y posterior HTTP 404 |
| SM-10 | Protección de edición | PASS local; no ejecutado sobre originales en producción |
| SM-11 | Protección de eliminación | PASS local; no ejecutado sobre originales en producción |
| SM-12 | Rechazo de SKU reservado | PASS: HTTP 409 sobre producto temporal propio |
| SM-13 | Análisis IA | PASS: fallback válido, 9/9 recomendaciones |
| SM-14 | Descarga CSV | PASS: 9 registros y 7 columnas |
| SM-15 | Recarga de rutas SPA | PASS: 6/6 verificaciones |
| SM-16 | Diseño móvil | PASS: 12/12 verificaciones |
| SM-17 | CORS | PASS: origen de producción autorizado |
| SM-18 | Encabezados de respuesta | PASS con alcance limitado: CORS y encabezados dinámicos observados |
| SM-19 | Rate limiting | PASS con alcance limitado: evidencia local y límites observados en producción |
| SM-20 | Revisión de logs y limpieza | Limpieza PASS; revisión de logs con alcance limitado |

Los identificadores coinciden con el plan operativo definido en [RUNBOOK.md](RUNBOOK.md).

No realizar pruebas destructivas, pruebas de carga ni agotamiento deliberado de recursos sobre la infraestructura pública.

Las verificaciones potencialmente destructivas sobre productos originales deben realizarse preferentemente en entornos aislados.

Si una comprobación no puede realizarse de manera segura en producción, registrar su estado y justificar la limitación.

### 28.1. Resultados y alcance de la ejecución

**Fecha:** 2026-12-04.

**Versión funcional evaluada:** v1.0.0.

**Rama de referencia:** feat/production-deployment.

**Commit del frontend:** 224e93b.

**Deployment de Vercel:** EehzjcZ98.

La inspección manual de Render confirmó el commit activo del backend 224e93b, correspondiente a la rama feat/production-deployment.

Distribución de los 20 escenarios:

- 18 escenarios aprobados según su alcance, con evidencia de producción y conciliaciones complementarias.
- 2 escenarios de protección aprobados localmente y restringidos en producción: SM-10 y SM-11.
- SM-20 está incluido entre los 18 escenarios aprobados; no constituye un escenario adicional.

Los 20 escenarios están clasificados. Esta clasificación no equivale a 20/20 pruebas aprobadas directamente en producción.

#### Regresión y verificaciones adicionales

| Ejecución | Resultado |
|---|---|
| Regresión automatizada integral local | 123/123 PASS |
| Prueba aislada adicional QA-19/RL-05 | 1/1 PASS |
| Controles internos de QA-19/RL-05 | 18/18 PASS |
| Verificaciones manuales históricas del frontend | 116/116 PASS |
| Navegación y recarga SPA en producción | 6/6 PASS |
| Responsive adicional en producción | 12/12 PASS |

La prueba aislada adicional utilizó una base de datos de testing independiente, sin solicitudes externas ni consumo de Gemini.

Los resultados corresponden a ejecuciones diferentes y no deben sumarse como una única suite.

#### CRUD controlado

Se creó un producto ficticio con SKU único, se modificó su stock, se verificó el rechazo de un SKU reservado y se eliminó exclusivamente el producto propio.

Secuencia observada: HTTP 201, 200, 409, 204 y posterior 404.

No se modificaron ni eliminaron productos originales durante esta ejecución.

#### Análisis IA

Se realizó una única solicitud autorizada de análisis.

Resultado: HTTP 200, source=fallback, 9 productos críticos y 9 recomendaciones válidas.

Se verificaron las cantidades sugeridas y las prioridades conforme a las reglas deterministas del backend.

Distribución: 4 CRITICAL, 4 HIGH y 1 MEDIUM.

El consumo observado pasó de 1/10 a 2/10. El presupuesto es compartido, por lo que esta observación no constituye una medición aislada de todos los intentos del proveedor.

La aprobación de SM-13 corresponde al fallback y no confirma una generación exitosa de Gemini.

#### Rate limiting y encabezados

Se observaron límites de 10/minute para escrituras, 5/minute para eliminaciones y 3/minute para análisis IA.

POST y PATCH mostraron consumo del contador de escrituras. DELETE mostró su límite correspondiente.

La respuesta HTTP 409 de protección no incluyó los encabezados dinámicos observados en las operaciones exitosas.

No se provocó deliberadamente HTTP 429 en producción. La comprobación de rechazo y recuperación se realizó en el entorno aislado.

#### Conciliación final y logs

La conciliación final confirmó:

- 14/14 SKUs originales presentes.
- 0 SKUs originales faltantes.
- 0 productos adicionales en la captura final.
- 0 SKUs duplicados.
- Ausencia del producto temporal propio.
- 9/9 productos críticos consistentes con los valores históricos comparados.

Se revisaron 630 líneas de logs históricos de Render correspondientes al intervalo 2026-12-04 03:15:01 a 03:59:55 UTC. Se conciliaron las operaciones CRUD y el análisis IA; no se observaron respuestas HTTP 5xx en el extracto revisado. Los HTTP 409 y 404 del smoke fueron esperados. La conclusión no se extiende a otros intervalos.

A las 03:54:40.077300406 UTC se registró una excepción ServerError durante el análisis de Gemini, seguida del fallback determinista y HTTP 200. La causa raíz del proveedor no fue determinada.

#### Observaciones de ejecución

- El primer validador de encabezados no admitía timestamps Unix decimales. La evidencia HTTP fue reconciliada sin repetir operaciones.
- El primer validador de IA omitía MEDIUM. El resultado fue reconciliado contra el código, el esquema y las reglas documentadas.
- Se observó latencia aproximada de 27 a 28 segundos en determinadas solicitudes. Es compatible con cold start, sin confirmar su causa.
- El build de Vercel finalizó correctamente con advertencias no bloqueantes.
- No se realizaron pruebas de carga ni agotamiento deliberado de recursos.

La evaluación técnica y la aceptación de riesgos están completadas. E.4 emitió GO condicionado al alcance de portfolio.

## 29. Criterios de entrada y salida

### Criterios de entrada

- Funcionalidades implementadas.
- Dependencias disponibles.
- Entorno aislado.
- Datos de prueba definidos.
- Reglas de negocio identificadas.
- Configuración de pruebas preparada.

### Criterios de salida

- Regresión automatizada satisfactoria.
- Ausencia de defectos bloqueantes conocidos.
- Restricciones de integridad verificadas.
- Pruebas PostgreSQL satisfactorias.
- Compilación frontend exitosa.
- Observaciones pendientes revisadas.
- Riesgos residuales documentados.
- Evidencias actualizadas.
- Smoke testing completado o limitaciones justificadas.
- Limpieza de productos temporales propios.

El cumplimiento de estos criterios no implica ausencia absoluta de defectos.

## 30. Evidencias

Las evidencias visuales se almacenan en:

```text
docs/screenshots/
```

### Evidencias existentes

| Evidencia | Propósito |
|---|---|
| Dashboard general | Indicadores principales |
| Catálogo de productos | Gestión de inventario |
| Formulario de producto | Operaciones CRUD |
| Inventario crítico | Clasificación de productos |
| Análisis Gemini | Integración de IA |
| Swagger UI | Documentación REST |
| Pytest | Ejecuciones automatizadas |

Las capturas históricas pueden corresponder a versiones anteriores.

### Evidencias incorporadas durante la preparación del release

| Evidencia | Archivo | Estado |
|---|---|---|
| Regresión automatizada definitiva | Pytest.png | 123/123 PASS |
| Concurrencia PostgreSQL | PostgreSQL_Concurrency.png | 7/7 PASS |
| Demo Mode | Dashboard_general.png | Disponible |
| Protección de productos | Catalogo_productos.png | Disponible |
| Análisis fallback | Analisis_Fallback.png | Disponible |
| Manejo de HTTP 429 | Rate_Limiting.png | Disponible |
| Viewport desktop | Responsive_Desktop.png | Disponible |
| Viewport tablet | Responsive_Tablet.png | Disponible |
| Viewport mobile | Responsive_Mobile.png | Disponible |
| Verificaciones de timeout | Timeout_Testing.png | Disponible |

El conjunto contiene 14 archivos PNG, incluyendo evidencias históricas y capturas actualizadas.

Consultar el [índice de evidencias](screenshots/README.md) para visualizar las capturas.

La compilación definitiva se encuentra documentada mediante sus resultados observados en la sección 24.1.

### Evidencias de seguridad de infraestructura

Las verificaciones de SEC-02 se documentan mediante los resultados de inspección SQL, permisos efectivos, validaciones de acceso, conectividad y limpieza de objetos temporales.

Resultado: 42/42 PASS.

Consultar el registro de SEC-02 en la sección 26 y el anexo correspondiente de [SECURITY.md](SECURITY.md).

### Evidencias de producción y controles residuales

- Smoke testing v1.0.0: ejecución registrada en la sección 28, con restricciones explícitas.
- Rate limiter: prueba aislada y evidencia de límites observados en Render; sin provocar HTTP 429 en producción.
- Permisos efectivos y RLS en ai_usage: verificados mediante SQL de solo lectura.
- Presupuesto persistente: conciliado mediante SM-13, PostgreSQL y reinicio natural confirmado por el responsable.
- Rutas SPA en Vercel: 6/6 verificaciones adicionales aprobadas.


Las evidencias deben corresponder al escenario que documentan.

No deben incluir credenciales, tokens, cadenas privadas de conexión ni información sensible.

## 31. Riesgos y limitaciones

| Riesgo | Control | Limitación residual |
|---|---|---|
| Modificación de originales | Protección por SKU | Escrituras administrativas fuera del control |
| Sobreocupación | Advisory lock | Requiere operaciones que respeten el mecanismo |
| Consumo excesivo de IA | Presupuesto diario | No controla costos exactos ni tokens |
| Manipulación de IP | Proxy headers desactivados | Contadores posiblemente compartidos |
| Fallos de Gemini | Fallback | Menor contextualización |
| Interferencia entre visitantes | Límites de recursos | Catálogo compartido |
| Regresiones visuales | Testing manual | Sin automatización E2E |
| Reinicio del backend | Persistencia PostgreSQL | Rate limiting en memoria se reinicia |
| Respuestas obsoletas | Guardas de revisión | Sin sincronización en tiempo real entre visitantes |
| Timeout durante escritura | Mensajes y manejo de errores | La operación puede completarse en el servidor |
| Datos históricos incompatibles | Validación y revisión preventiva | Sin migraciones versionadas |
| Diferencias entre navegadores | Responsive Testing | Sin matriz exhaustiva cross-browser |
| Acceso directo no autorizado a PostgreSQL | RLS, permisos restringidos y Data API deshabilitada | Rol de conexión con privilegios elevados; ai_usage verificada según alcance, sin auditoría exhaustiva |

Los riesgos residuales corresponden al alcance de una demostración pública de portfolio.

Consultar [SECURITY.md](SECURITY.md).

## 32. Roadmap de Quality Assurance

- Integración continua mediante GitHub Actions.
- Ejecución automática de pruebas en pull requests.
- Medición de cobertura mediante pytest-cov.
- Automatización E2E mediante Playwright.
- Regresión visual automatizada.
- Pruebas de accesibilidad.
- Cross-browser Testing.
- Validación sobre dispositivos físicos.
- Contract Testing entre frontend y backend.
- Pruebas de carga en infraestructura aislada.
- Análisis estático de seguridad.
- Validación de un rol de servicio PostgreSQL con privilegios mínimos.
- Escaneo automatizado de dependencias.
- Reportes automatizados de ejecución.
- Pruebas de recuperación y rollback.
- Observabilidad de errores en producción.

Estas actividades constituyen mejoras futuras y no se presentan como implementadas.

## 33. Conclusión

RetailFlow AI incorpora una estrategia de testing orientada a la funcionalidad, integridad de datos, resiliencia y protección de recursos.

La suite evolucionó de 36 a 123 pruebas automatizadas, con 123/123 resultados satisfactorios en la regresión integral definitiva local.

Se incorporaron escenarios negativos, valores límite, validaciones de contratos, controles de seguridad y pruebas de concurrencia PostgreSQL.

Las verificaciones manuales del frontend obtuvieron 116/116 resultados satisfactorios, incluyendo 59 verificaciones originales, 13 verificaciones de regresión QA-18A y 44 verificaciones posteriores a la migración de React Router.

Las verificaciones de seguridad de infraestructura asociadas a SEC-02 obtuvieron 42/42 resultados satisfactorios, incluyendo controles de RLS, permisos efectivos, permisos predeterminados, conectividad y acceso no autorizado a products.

Las verificaciones posteriores al despliegue de ai_usage fueron conciliadas en 10.9.8.B y C.3: estructura, permisos efectivos, RLS, restricciones públicas y presupuesto persistente. SEC-02 queda técnicamente cerrado dentro del alcance evaluado.

Los resultados aportan evidencia sobre el comportamiento de la aplicación dentro de los escenarios evaluados.

La regresión automatizada definitiva y las verificaciones manuales locales fueron completadas satisfactoriamente. El smoke testing de producción fue ejecutado con alcance controlado. Sus resultados, restricciones y observaciones se registran en la sección 28. El Quality Gate final se cerró técnicamente con GO condicionado; consultar el registro de 10.9.8.E.

El aseguramiento de calidad se considera una actividad continua que acompaña la evolución del proyecto.

## 34. Documentación relacionada

- [README](../README.md)
- [Arquitectura del sistema](ARCHITECTURE.md)
- [Runbook operativo](RUNBOOK.md)
- [Integración de inteligencia artificial](AI_USAGE.md)
- [Seguridad y riesgos residuales](SECURITY.md)

## Registro final de Quality Gate — 10.9.8.E

Fecha de referencia: 2026-12-04.

Versión: v1.0.0.
Alcance: demostración pública de portfolio con datos ficticios.
Rama: feat/production-deployment.
Commit técnico: 224e93b384bfd4c69626f28acc5bdbdaa59cecc9.

### Resultados consolidados

- Regresión automatizada: 123/123 PASS.
- Pruebas PostgreSQL incluidas en la regresión: 7/7 PASS.
- Prueba aislada adicional QA-19/RL-05: 1/1 PASS.
- Controles internos de dicha prueba: 18/18 PASS.
- Verificaciones manuales históricas: 116/116 PASS.
- Navegación y recarga SPA adicional: 6/6 PASS.
- Responsive adicional: 12/12 PASS.
- Smoke testing: 20/20 evaluados; 18 aprobados según alcance y 2 restringidos en producción, aprobados localmente.
- SEC-02 histórico: 42/42 PASS.
- Inspección SQL posterior: 18/18 controles ejecutados y conciliados.
- Criterios de cierre técnico SEC-02: 6/6.
- Riesgos residuales aceptados: 18/18.
- Productos originales presentes en conciliación final: 14/14.
- Productos temporales propios pendientes de limpieza: 0.

Los resultados pertenecen a ejecuciones diferentes. No deben sumarse como una única suite.

### Matriz de los 40 criterios

| ID | Criterio | Evidencia | Estado definitivo |
|---|---|---|---|
| QG-01 | Regresión automatizada | 123/123 | PASS |
| QG-02 | PostgreSQL | 7/7 | PASS |
| QG-03 | Frontend manual | 116/116 | PASS |
| QG-04 | Compilación definitiva | Vercel Ready | PASS |
| QG-05 | Integridad y compatibilidad | Datos conciliados | PASS |
| QG-06 | Smoke testing | 20/20 evaluados | PASS - SCOPE |
| QG-07 | Limpieza propia | HTTP 404 y catálogo final | PASS |
| QG-08 | Defectos bloqueantes conocidos | Evaluación A-D | PASS - SCOPE |
| QG-09 | Versión funcional | v1.0.0 | PASS |
| QG-10 | Commit frontend | 224e93b | PASS |
| QG-11 | Commit backend | 224e93b | PASS |
| QG-12 | APP_ENV | production | PASS |
| QG-13 | DEBUG | false, historial confirmado | PASS |
| QG-14 | Demo Mode | SM-06 | PASS |
| QG-15 | Capacidad máxima | 50 | PASS |
| QG-16 | Presupuesto diario | 10 | PASS |
| QG-17 | Configuración y recuperación | CFG-01 a CFG-08, RR-04 | ACCEPTED WITH CONDITIONS |
| QG-18 | Remediación products | SEC-02, 42/42 | PASS |
| QG-19 | Existencia ai_usage | SQL-01 | PASS |
| QG-20 | Estructura y restricciones | SQL-02 a SQL-04 | PASS |
| QG-21 | Permisos PUBLIC | SQL-06 | PASS |
| QG-22 | Permisos anon | SQL-07, RES-01 | PASS |
| QG-23 | Permisos authenticated | SQL-08, RES-02 | PASS |
| QG-24 | Conexión autorizada | SQL-05, CFG-02 | PASS - SCOPE |
| QG-25 | RLS | SQL-10 | PASS |
| QG-26 | Políticas y accesos | SQL-11 a SQL-13 | PASS - SCOPE |
| QG-27 | Presupuesto persistente | SQL-14/15, EXT-04 | PASS - SCOPE |
| QG-28 | SEC-02 | C.3, 6/6 | PASS - SCOPE |
| QG-29 | CORS | SM-17/18 | PASS |
| QG-30 | QA-19 y rate limiting | RL-05, SM-19 | PASS - SCOPE |
| QG-31 | Protección de originales | SM-10 a SM-12 | PASS - SCOPE |
| QG-32 | Estado público demo | SM-06 | PASS |
| QG-33 | Contrato IA y fallback | SM-13 | PASS |
| QG-34 | Logs | SM-20 | PASS - SCOPE |
| QG-35 | Evidencias documentales | DOC-03/04 | PASS |
| QG-36 | Integridad documental | CON-06 y auditorías | PASS |
| QG-37 | Aceptación de riesgos | 18/18 | PASS |
| QG-38 | Diff definitivo | R3.2, QGD-17 | PASS |
| QG-39 | Documentación final | R3.2, QGD-18 | PASS |
| QG-40 | GO/NO-GO | GO condicionado al alcance de portfolio | PASS - SCOPE |

Baseline anterior a la aplicación documental: 36 PASS según alcance, 1 aceptación condicionada y 3 pendientes; 37/40 satisfechos o aceptados.

E.3 verificó la aplicación e integridad documental mediante R3.2 (18/18). E.4 emitió GO condicionado al alcance de portfolio.

### Matriz final de smoke testing

18 escenarios aprobados según alcance y 2 restringidos en producción y aprobados localmente (SM-10 y SM-11). La sección 28 conserva la matriz histórica de ejecución anterior a la conciliación de logs; su fila SM-20 queda supersedida por esta matriz final.

| ID | Validación | Estado |
|---|---|---|
| SM-01 | Health check | PASS: HTTP 200, entorno production |
| SM-02 | Swagger UI | PASS: documentación y OpenAPI disponibles |
| SM-03 | Dashboard | PASS: disponible |
| SM-04 | Catálogo | PASS: catálogo accesible |
| SM-05 | Inventario crítico | PASS: 5 productos con stock bajo y 4 agotados |
| SM-06 | Estado y configuración demo | PASS: capacidad 50, presupuesto 10, 14 SKUs protegidos |
| SM-07 | Creación de producto de prueba | PASS: HTTP 201 |
| SM-08 | Edición de producto de prueba | PASS: HTTP 200 |
| SM-09 | Eliminación de producto de prueba | PASS: HTTP 204 y posterior HTTP 404 |
| SM-10 | Protección de edición | PASS local; no ejecutado sobre originales en producción |
| SM-11 | Protección de eliminación | PASS local; no ejecutado sobre originales en producción |
| SM-12 | Rechazo de SKU reservado | PASS: HTTP 409 sobre producto temporal propio |
| SM-13 | Análisis IA | PASS: fallback válido, 9/9 recomendaciones |
| SM-14 | Descarga CSV | PASS: 9 registros y 7 columnas |
| SM-15 | Recarga de rutas SPA | PASS: 6/6 verificaciones |
| SM-16 | Diseño móvil | PASS: 12/12 verificaciones |
| SM-17 | CORS | PASS: origen de producción autorizado |
| SM-18 | Encabezados de respuesta | PASS con alcance limitado: CORS y encabezados dinámicos observados |
| SM-19 | Rate limiting | PASS con alcance limitado: evidencia local y límites observados en producción |
| SM-20 | Revisión de logs y limpieza | PASS: logs históricos conciliados y limpieza confirmada dentro del alcance |

### Limitaciones de evidencia

SM-10 y SM-11 no se ejecutaron contra productos originales en producción. SM-19 no provocó deliberadamente HTTP 429 público. La validación de rechazo y recuperación se realizó en un entorno aislado.

SM-13 confirma un fallback válido, no una generación exitosa de Gemini. El error ServerError está registrado; su causa raíz no fue determinada.

SM-20 incluye revisión histórica de logs y conciliación posterior del catálogo. No implica ausencia de errores fuera del intervalo revisado.

El rol postgres se confirmó en la configuración de conexión; no se consultó directamente una sesión activa del backend.

El reinicio natural entre SM-13 y la inspección SQL fue confirmado por el responsable mediante logs. Su timestamp exacto y extracto no fueron incorporados al registro de evidencias.

No se realizó un ensayo de recuperación. Consultar SECURITY.md y RUNBOOK.md para la aceptación de riesgos y las condiciones de recuperación.

No se identificaron defectos bloqueantes conocidos dentro del alcance evaluado.

## Decisión definitiva — 10.9.8.E.4

Fecha: 2026-12-04. GO — CONDITIONAL para demostración pública de portfolio con datos ficticios. NO-GO para uso comercial real o datos sensibles.

40/40 criterios satisfechos o aceptados: 39 aprobados según alcance y 1 condicionado (QG-17 / RR-04). QG-40 registra la decisión, no una segunda aceptación de riesgo. No implica cobertura total ni ausencia absoluta de defectos.

| ID | Condición obligatoria |
|---|---|
| GC-01 | Solo datos ficticios |
| GC-02 | Demo Mode activo |
| GC-03 | Capacidad máxima 50 |
| GC-04 | Presupuesto persistente de 10 reservas diarias |
| GC-05 | Protección de 14 SKUs originales |
| GC-06 | Permisos restringidos y RLS |
| GC-07 | Data API deshabilitada |
| GC-08 | Rate limiting, CORS y proxy validados |
| GC-09 | APP_ENV=production y DEBUG=false |
| GC-10 | Excluir rollback ordinario a 633d68a |
| GC-11 | Aplicar REC-01 a REC-12 en recuperación |
| GC-12 | Reevaluar ante cambios sustanciales o ampliación de alcance |

No se repitieron pruebas ni se autorizan operaciones Git de escritura, recuperación o publicación mediante esta decisión.
