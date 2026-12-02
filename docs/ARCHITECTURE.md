
# Arquitectura del Sistema — RetailFlow AI

**Versión:** 1.0.0
**Estado:** Release en preparación.

Este documento describe la arquitectura técnica, los componentes, los flujos de datos y las decisiones de diseño de RetailFlow AI, una aplicación Full Stack orientada a la gestión inteligente de inventarios en el sector retail.

Las mejoras correspondientes a v1.0.0 fueron validadas localmente. Su despliegue y validación definitiva en producción están pendientes.

## 1. Principios de diseño

La arquitectura se fundamenta en los siguientes principios:

- Separación de responsabilidades entre frontend y backend.
- Centralización de las reglas de negocio en el servidor.
- Validación estructural y semántica de datos.
- Persistencia relacional e integridad transaccional.
- Resiliencia ante fallos de servicios externos.
- Protección de recursos en entornos públicos.
- Control de concurrencia en PostgreSQL.
- Configuración independiente por entorno.
- Testabilidad y reproducibilidad.

### Inteligencia artificial complementaria

Las cantidades sugeridas de reposición se calculan exclusivamente mediante reglas deterministas en el backend.

Google Gemini aporta contextualización, priorización y recomendaciones operativas, pero no controla las cantidades finales ni modifica directamente el inventario.

## 2. Arquitectura de alto nivel

RetailFlow AI utiliza una arquitectura Full Stack desacoplada, compuesta por un cliente web, una API REST modular, una base de datos relacional y un proveedor externo de inteligencia artificial.

```mermaid
flowchart TD
    U[Usuario] --> F[React + TypeScript]
    F -->|HTTP / JSON| A[FastAPI + Uvicorn]

    A --> H[Health Router]
    A --> P[Products Router]
    A --> I[Inventory Router]
    A --> AI[AI Router]
    A --> DS[Demo Status Router]

    P --> DP[Demo Protection]
    P --> ORM[SQLAlchemy]

    I --> IS[Inventory Service]
    I --> RS[Report Service]

    AI --> AS[AI Service]
    AS --> IS
    AS --> BS[AI Budget Service]

    DP --> ORM
    DS --> ORM
    IS --> ORM
    RS --> ORM
    BS --> ORM

    ORM --> DB[(SQLite / PostgreSQL)]

    AS --> G[Google Gemini API]
    AS --> FB[Fallback determinista]
```

Los controles de rate limiting se aplican sobre las operaciones correspondientes de escritura y análisis.

### Responsabilidades por capa

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Presentación | React, Tailwind CSS | Interfaz y experiencia de usuario |
| Contratos frontend | TypeScript | Tipado de datos y respuestas |
| Comunicación | Fetch API | Solicitudes HTTP y manejo de errores |
| Servidor ASGI | Uvicorn | Procesamiento de solicitudes |
| API REST | FastAPI | Exposición y coordinación de endpoints |
| Validación | Pydantic v2 | Validación y serialización |
| Servicios | Python | Reglas de negocio |
| Persistencia | SQLAlchemy | Acceso relacional y transacciones |
| Base de datos | SQLite / PostgreSQL | Almacenamiento e integridad |
| Protección | SlowAPI y Demo Mode | Control de frecuencia y recursos |
| IA externa | Google GenAI SDK | Análisis contextual |
| Testing | Pytest, HTTPX | Verificación funcional y de integración |

El backend constituye la fuente de verdad para las reglas de negocio, las restricciones del catálogo y el presupuesto de inteligencia artificial.

## 3. Arquitectura de despliegue

### 3.1. Producción

```mermaid
flowchart LR
    U[Navegador] -->|HTTPS| V[Vercel]
    V -->|Entrega SPA| U
    U -->|HTTPS REST API| R[Render]
    R -->|SQLAlchemy / PostgreSQL| P[(Supabase)]
    R -->|Google GenAI SDK| G[Gemini API]
```

| Componente | Plataforma |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Base de datos | Supabase PostgreSQL |
| Inteligencia artificial | Google Gemini API |
| Repositorio | GitHub |

El frontend se distribuye como una aplicación SPA compilada mediante Vite.

Las solicitudes HTTP se realizan directamente desde el navegador hacia el backend de Render.

El acceso a PostgreSQL y Gemini se concentra en el backend. Las credenciales privadas no forman parte del bundle del frontend.

### 3.2. Desarrollo y testing

| Entorno | Frontend | Backend | Persistencia |
|---|---|---|---|
| Desarrollo | Vite, puerto 5173 | Uvicorn, puerto 8000 | SQLite |
| Testing funcional | No requerido | FastAPI TestClient | SQLite en memoria |
| Testing de concurrencia | No requerido | Servicios y persistencia | PostgreSQL 16 aislado |
| Producción | Vercel | Render | Supabase PostgreSQL |

SQLite facilita el desarrollo sin infraestructura externa.

PostgreSQL permite verificar los mecanismos de concurrencia utilizados en producción.

Las pruebas automatizadas nunca deben ejecutarse contra la base de datos de producción.

## 4. Arquitectura del frontend

El frontend utiliza React 18, TypeScript y Vite, con Tailwind CSS para la presentación visual y React Router DOM 7.18.7 para la navegación SPA.

### 4.1. Organización lógica

| Módulo | Responsabilidad |
|---|---|
| `src/App.tsx` | Coordinación de vistas y estados |
| `src/components/layout/` | Navegación y estructura general |
| `src/components/common/` | Componentes reutilizables |
| `src/components/products/` | Gestión de productos |
| `src/components/ai/` | Visualización de análisis |
| `src/services/api.ts` | Cliente HTTP centralizado |
| `src/types/` | Contratos TypeScript |
| `vercel.json` | Rewrites para navegación SPA |

### 4.2. Comunicación HTTP

El módulo `api.ts` centraliza las solicitudes mediante Fetch API.

Sus responsabilidades incluyen:

- Configuración de la URL base.
- Serialización de solicitudes JSON.
- Interpretación de respuestas HTTP.
- Normalización de errores mediante `ApiError`.
- Interpretación de `Retry-After`.
- Cancelación de solicitudes mediante `AbortSignal.timeout()`.
- Descarga de reportes CSV.
- Consulta del estado público del modo demo.

La URL del backend se configura mediante:

```env
VITE_API_BASE_URL=http://localhost:8000
```

En producción apunta al servicio de Render.

Los contratos TypeScript representan las estructuras expuestas por los esquemas Pydantic del backend.

### 4.3. Timeouts HTTP

| Operación | Timeout |
|---|---|
| Productos, inventario, reportes y demo | 90 segundos |
| Análisis de inteligencia artificial | 120 segundos |

El cliente HTTP utiliza `AbortSignal.timeout()` para limitar el tiempo de espera.

Cuando se produce un `TimeoutError`, la interfaz presenta un mensaje contextual y permite recuperar el flujo de trabajo.

La cancelación del cliente no garantiza que el servidor interrumpa una operación que ya comenzó.

Por este motivo, un timeout durante una operación de escritura no implica necesariamente que la operación haya fallado en la base de datos.

### 4.4. Gestión y sincronización de estados

`App.tsx` coordina los estados de productos, inventario, modo demo, análisis de IA, carga y notificaciones.

Para reducir inconsistencias se utilizan los siguientes mecanismos:

| Mecanismo | Objetivo |
|---|---|
| Identificadores de solicitudes | Evitar que respuestas antiguas sobrescriban datos recientes |
| Revisión del inventario | Identificar cambios que invalidan análisis previos |
| Invalidación después de CRUD | Evitar recomendaciones sobre datos modificados |
| Invalidación mediante refresco manual | Solicitar una nueva evaluación del inventario |
| Referencias de operaciones en curso | Prevenir envíos duplicados |
| Bloqueo de modales | Evitar cierres durante operaciones pendientes |
| Limpieza de temporizadores | Controlar el ciclo de vida de notificaciones |

```mermaid
sequenceDiagram
    participant U as Usuario
    participant F as Frontend
    participant A as API

    U->>F: Solicitar analisis
    F->>F: Capturar revision del inventario
    F->>A: POST /ai/analyze-inventory

    U->>F: Modificar producto
    F->>A: PATCH /products/id
    A-->>F: Actualizacion exitosa

    F->>F: Incrementar revision
    F->>F: Invalidar analisis anterior

    A-->>F: Respuesta del analisis pendiente

    alt Revision modificada
        F->>F: Descartar resultado obsoleto
    else Revision sin cambios
        F->>F: Mostrar resultado
    end
```

Este mecanismo protege la consistencia de los estados observados por el cliente.

No proporciona sincronización en tiempo real entre visitantes ni garantiza que todas las consultas del dashboard correspondan a una única instantánea transaccional.

### 4.5. Navegación SPA

La configuración de Vercel redirige las rutas de la aplicación hacia `index.html`.

Esto permite:

- Acceder directamente a las vistas.
- Recargar el navegador sin perder la sección actual.
- Evitar errores 404 del servidor estático.

### 4.6. Integración con Demo Mode

El frontend consulta `GET /demo/status` para conocer:

- Activación del modo demo.
- SKUs protegidos.
- Capacidad disponible.
- Presupuesto diario de IA.
- Intentos utilizados y restantes.

La interfaz comunica estas restricciones y deshabilita las acciones no permitidas sobre productos originales.

Los controles visuales mejoran la experiencia de usuario, pero no sustituyen las validaciones del backend.

## 5. Arquitectura del backend

El backend utiliza FastAPI con una organización modular basada en routers, servicios, modelos y esquemas.

### 5.1. Routers

| Módulo | Responsabilidad |
|---|---|
| `routers/health.py` | Estado de la aplicación |
| `routers/products.py` | Operaciones CRUD |
| `routers/inventory.py` | Indicadores, alertas y reportes |
| `routers/ai.py` | Análisis inteligente |
| `routers/demo.py` | Estado público de la demo |

Los routers reciben solicitudes, validan parámetros, inyectan dependencias y coordinan las operaciones.

### 5.2. Servicios

| Módulo | Responsabilidad |
|---|---|
| `inventory_service.py` | Clasificación y métricas |
| `report_service.py` | Generación de reportes CSV |
| `ai_service.py` | Orquestación de Gemini y fallback |
| `ai_budget_service.py` | Reserva atómica del presupuesto de IA |

### 5.3. Componentes transversales

| Módulo | Responsabilidad |
|---|---|
| `app/config.py` | Configuración mediante variables de entorno |
| `app/database.py` | Engine y sesiones de SQLAlchemy |
| `app/demo.py` | Protección del catálogo |
| `app/limiter.py` | Configuración de SlowAPI |
| `app/data/seed_products.py` | Datos originales y SKUs protegidos |
| `app/models/` | Modelos de persistencia |
| `app/schemas/` | Contratos y validaciones Pydantic |
| `app/main.py` | Inicialización y composición de la API |

### 5.4. Inyección de dependencias

FastAPI utiliza `Depends(get_db)` para proporcionar sesiones de SQLAlchemy a las operaciones que requieren persistencia.

Durante las pruebas, las dependencias pueden reemplazarse mediante `dependency_overrides`.

Esto permite verificar los endpoints sin utilizar la infraestructura de producción.

## 6. Modelo de datos y persistencia

### 6.1. Modelo relacional

```mermaid
erDiagram
    PRODUCTS {
        integer id PK
        string name
        string sku UK
        string category
        float price
        integer stock
        integer minimum_stock
        datetime created_at
    }

    AI_USAGE {
        date usage_date PK
        integer request_count
    }
```

Las tablas son independientes y no requieren relaciones mediante claves foráneas.

### 6.2. Tabla products

| Campo | Responsabilidad |
|---|---|
| `id` | Identificador del producto |
| `name` | Nombre descriptivo |
| `sku` | Código único |
| `category` | Categoría comercial |
| `price` | Precio unitario |
| `stock` | Existencias actuales |
| `minimum_stock` | Umbral mínimo |
| `created_at` | Fecha de creación |

La unicidad del SKU se protege mediante validaciones de aplicación y una restricción de base de datos.

Los esquemas Pydantic aplican restricciones adicionales sobre los datos recibidos.

### 6.3. Tabla ai_usage

| Campo | Responsabilidad |
|---|---|
| `usage_date` | Fecha UTC y clave primaria |
| `request_count` | Cantidad de intentos reservados |

La clave primaria garantiza un único contador por fecha.

Una restricción CHECK impide almacenar contadores negativos.

El consumo diario se conserva mientras permanezca disponible la base de datos.

### 6.4. Gestión de conexiones

SQLAlchemy configura el motor según la URL de conexión.

Para PostgreSQL se utiliza el driver psycopg2 y mecanismos de comprobación y reciclado de conexiones.

Las URLs con esquemas `postgres://` y `postgresql://` se normalizan a `postgresql+psycopg2://`.

### 6.5. Inicialización del esquema

Durante la inicialización de la aplicación se utiliza:

```python
Base.metadata.create_all(bind=engine)
```

Este mecanismo crea las tablas inexistentes, incluyendo `ai_usage`.

No modifica automáticamente las estructuras existentes ni sustituye un sistema de migraciones versionadas.

Alembic constituye una mejora futura.

## 7. Reglas de negocio de inventario

La clasificación se realiza en el backend.

| Estado | Condición |
|---|---|
| Agotado | `stock == 0` |
| Bajo stock | `0 < stock < minimum_stock` |
| Saludable | `stock > 0` y `stock >= minimum_stock` |

Las categorías son mutuamente excluyentes.

La cantidad sugerida de reposición se calcula mediante:

$$
suggested\_restock = \max(minimum\_stock - stock, 0)
$$

Esta regla garantiza cantidades no negativas.

El frontend y Gemini no reemplazan esta lógica determinista.

El servicio de reportes utiliza los datos del inventario para generar archivos CSV, disponibles mediante la API y el script independiente `scripts/generate_report.py`.

## 8. Arquitectura del modo demo

Demo Mode permite exponer públicamente la aplicación con restricciones configurables.

| Variable | Configuración de referencia |
|---|---|
| `DEMO_MODE` | `true` |
| `DEMO_MAX_PRODUCTS` | `50` |
| `DEMO_AI_DAILY_LIMIT` | `10` |

El modo demo está desactivado por defecto y debe habilitarse explícitamente.

### 8.1. Protección del catálogo

Los 14 productos originales se definen en:

```text
app/data/seed_products.py
```

La constante `PROTECTED_SKUS` se deriva de `SAMPLE_PRODUCTS`, evitando mantener listas independientes.

Cuando Demo Mode está activo:

- Los productos originales pueden consultarse.
- Los productos originales no pueden editarse ni eliminarse.
- Los SKUs reservados no pueden reutilizarse.
- Los productos de prueba pueden crearse, editarse y eliminarse.

Con 14 productos originales y un límite de 50, existen inicialmente 36 espacios disponibles.

El catálogo es compartido entre visitantes.

### 8.2. Flujo de creación

```mermaid
flowchart TD
    A[POST /products] --> B[Validaciones de entrada y frecuencia]
    B --> C{Modo demo activo?}

    C -->|No| H[Verificar unicidad]
    C -->|Si| D{SKU reservado?}

    D -->|Si| X[HTTP 409]
    D -->|No| E[Verificar capacidad]

    E --> F{Espacio disponible?}
    F -->|No| X
    F -->|Si| H

    H --> I{SKU duplicado?}
    I -->|Si| X
    I -->|No| J[Insertar producto]

    J --> K{Conflicto de integridad?}
    K -->|Si| L[Rollback]
    L --> X
    K -->|No| M[Commit]
    M --> N[HTTP 201]
```

### 8.3. Estado público

El endpoint `GET /demo/status` expone información sobre el catálogo y el presupuesto de IA.

La respuesta utiliza:

```http
Cache-Control: no-store
```

Cuando Demo Mode está desactivado, los campos `catalog` y `ai` son nulos.

El endpoint no expone credenciales ni confirma la disponibilidad efectiva de Gemini.

Los valores representan el estado observado durante la consulta y pueden cambiar debido a operaciones concurrentes.

## 9. Control de concurrencia

### 9.1. Capacidad del catálogo

Una validación basada únicamente en contar productos antes de insertar no garantiza el cumplimiento del límite bajo solicitudes simultáneas.

Dos transacciones podrían observar 49 productos e intentar crear un registro cada una.

Para evitar esta condición de carrera, PostgreSQL utiliza un advisory lock transaccional:

```sql
SELECT pg_advisory_xact_lock(:lock_id);
```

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
    A->>DB: INSERT
    A->>DB: COMMIT

    Note over A,DB: Liberacion del lock

    DB-->>B: Lock adquirido
    B->>DB: Contar productos
    DB-->>B: 50 productos
    B->>DB: Finalizar transaccion
    Note over B: HTTP 409
```

El bloqueo serializa las creaciones sujetas a la verificación de capacidad y se libera automáticamente mediante commit o rollback.

Esta garantía se aplica a las operaciones que respetan el mecanismo.

Las escrituras directas sobre PostgreSQL que omitan el advisory lock no están cubiertas.

### 9.2. Unicidad de SKU

La verificación previa de SKUs mejora la experiencia de usuario, pero no elimina las condiciones de carrera.

La restricción de unicidad de la base de datos constituye la garantía final de integridad.

Ante un `IntegrityError` durante las operaciones correspondientes, la sesión ejecuta rollback y la API devuelve HTTP 409.

### 9.3. Diferencias entre motores

SQLite permite validar funcionalmente las restricciones del catálogo.

El advisory lock utilizado es específico de PostgreSQL.

Por lo tanto, las pruebas funcionales con SQLite no constituyen evidencia suficiente de seguridad frente a concurrencia del catálogo en producción.

## 10. Arquitectura de inteligencia artificial

El servicio de IA coordina el motor de inventario, el presupuesto persistente, Gemini y el fallback determinista.

```mermaid
flowchart TD
    A[Solicitud de analisis] --> B[Consultar inventario critico]
    B --> C[Calcular cantidades deterministas]

    C --> D{Existen productos criticos?}
    D -->|No| FB[Resultado determinista]
    D -->|Si| E{API key disponible?}

    E -->|No| FB
    E -->|Si| F[Verificar presupuesto]

    F --> G{Intento autorizado?}
    G -->|No| FB
    G -->|Si| H[Invocar Gemini]

    H --> I{Respuesta valida?}
    I -->|No| FB
    I -->|Si| J[Resultado Gemini]

    H -->|Error| FB
```

### 10.1. Validación de respuestas

Las respuestas del proveedor se someten a controles estructurales y semánticos:

- JSON válido.
- Cumplimiento del esquema Pydantic.
- SKUs correspondientes a los productos críticos enviados.
- Ausencia de recomendaciones duplicadas.
- Cobertura de los productos críticos.
- Coincidencia de cantidades sugeridas.
- Valores de prioridad permitidos.

Las respuestas inválidas se descartan y se utiliza el fallback.

Estos controles reducen inconsistencias verificables, pero no garantizan la exactitud absoluta del contenido textual generado.

### 10.2. Fallback determinista

El fallback permite generar recomendaciones sin depender de Gemini.

Se utiliza ante situaciones como:

- Ausencia de credenciales.
- Presupuesto agotado.
- Fallos del proveedor.
- Respuestas inválidas.
- Fallos en la reserva del presupuesto.

La respuesta identifica su origen mediante `source`:

- `gemini`: análisis contextual validado.
- `fallback`: resultado determinista.

El análisis no ejecuta operaciones CRUD ni modifica el catálogo.

## 11. Presupuesto persistente de IA

El rate limiting no es suficiente para controlar el consumo global de un proveedor externo.

Por este motivo, Demo Mode incorpora un presupuesto compartido de intentos diarios.

### 11.1. Reserva atómica

La reserva utiliza un UPSERT condicional.

Representación conceptual:

```sql
INSERT INTO ai_usage (usage_date, request_count)
VALUES (:usage_date, 1)

ON CONFLICT (usage_date)
DO UPDATE SET
    request_count = ai_usage.request_count + 1

WHERE ai_usage.request_count < :daily_limit

RETURNING request_count;
```

La operación permite crear el contador diario, incrementarlo de forma atómica y rechazar reservas cuando se alcanza el límite.

Si el límite configurado es cero, la reserva se rechaza antes de ejecutar el UPSERT.

Cuando Demo Mode está desactivado, no se aplica este presupuesto.

### 11.2. Orden transaccional

```mermaid
sequenceDiagram
    participant S as AI Service
    participant B as Budget Service
    participant DB as PostgreSQL
    participant G as Gemini API

    S->>B: Reservar intento
    B->>DB: UPSERT condicional

    alt Presupuesto disponible
        DB-->>B: Reserva exitosa
        B->>DB: COMMIT
        B-->>S: Intento autorizado
        S->>G: generate_content()
        G-->>S: Respuesta o error
    else Limite alcanzado o error
        B-->>S: Intento no autorizado
        S->>S: Utilizar fallback
    end
```

La reserva se confirma antes de realizar la llamada externa.

Esto evita mantener abierta la transacción de reserva durante la espera del proveedor.

Los intentos reservados no se reembolsan si Gemini falla o si el cliente descarta posteriormente una respuesta obsoleta.

### 11.3. Persistencia y reinicio

Cada fecha UTC dispone de un contador independiente.

El cambio de fecha habilita un nuevo presupuesto sin necesidad de ejecutar una tarea programada.

Los registros históricos permanecen almacenados.

El presupuesto controla intentos iniciados por la aplicación, no el consumo exacto de tokens, solicitudes internas del SDK ni costos de facturación.

Consultar [AI_USAGE.md](AI_USAGE.md) para conocer la estrategia de integración y validación.

## 12. Seguridad y resiliencia

### 12.1. Controles principales

| Control | Implementación |
|---|---|
| Validación de entradas | Pydantic |
| Integridad de SKU | Restricción de unicidad |
| Protección del catálogo | Demo Mode |
| Capacidad concurrente | PostgreSQL advisory lock |
| Presupuesto persistente | UPSERT condicional |
| Rate limiting | SlowAPI |
| Control de orígenes | CORS allowlist |
| Credenciales | Variables de entorno del backend |
| Resiliencia de IA | Fallback determinista |
| Resiliencia HTTP | Timeouts y manejo de errores |

### 12.2. Rate limiting e identificación del cliente

| Operación | Límite predeterminado |
|---|---|
| POST y PATCH de productos | 10/minute |
| DELETE de productos | 5/minute |
| POST de análisis IA | 3/minute |

SlowAPI utiliza `request.client.host` como identificador del cliente.

La aplicación no interpreta directamente encabezados `X-Forwarded-For` ni `X-Real-IP`.

Los contadores se almacenan en memoria y no se distribuyen entre procesos o instancias.

### 12.3. Decisión sobre proxies en Render

Durante las verificaciones de despliegue se observó que encabezados manipulados podían modificar la dirección registrada por Uvicorn.

Se adoptó el siguiente Start Command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

Las verificaciones posteriores confirmaron que los encabezados manipulados dejaron de alterar la dirección registrada en los logs.

La validación integral del nuevo limitador en producción permanece pendiente del despliegue de v1.0.0.

El principal trade-off es que varios visitantes pueden compartir la dirección del proxy local y, por lo tanto, los límites de frecuencia correspondientes.

### 12.4. CORS

Los orígenes permitidos se configuran mediante `CORS_ORIGINS`.

En producción se utiliza el dominio estable del frontend de Vercel.

La API expone los encabezados necesarios para interpretar el rate limiting y descargar reportes CSV:

- `Retry-After`.
- `X-RateLimit-Limit`.
- `X-RateLimit-Remaining`.
- `X-RateLimit-Reset`.
- `Content-Disposition`.

CORS no sustituye la autenticación ni impide solicitudes HTTP directas.

### 12.5. Manejo de errores

| Código HTTP | Situación |
|---|---|
| 200 | Operación exitosa o análisis fallback |
| 201 | Creación exitosa |
| 204 | Eliminación exitosa |
| 403 | Operación sobre producto protegido |
| 404 | Recurso inexistente |
| 409 | Conflicto de SKU o capacidad |
| 422 | Error de validación |
| 429 | Límite de frecuencia excedido |

El frontend interpreta los códigos HTTP y presenta mensajes contextualizados.

La disponibilidad de Gemini no es indispensable para generar recomendaciones deterministas.

La disponibilidad del backend y de la base de datos continúa siendo necesaria para consultar el inventario.

Consultar [SECURITY.md](SECURITY.md) para conocer el modelo de exposición, las protecciones y los riesgos residuales.

## 13. Configuración por entorno

Pydantic Settings centraliza la configuración del backend.

| Grupo | Variables |
|---|---|
| Aplicación | `APP_NAME`, `APP_ENV`, `DEBUG` |
| Persistencia | `DATABASE_URL` |
| Inteligencia artificial | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Comunicación | `CORS_ORIGINS` |
| Rate limiting | `RATE_LIMIT_WRITE`, `RATE_LIMIT_DELETE`, `RATE_LIMIT_AI` |
| Demo Mode | `DEMO_MODE`, `DEMO_MAX_PRODUCTS`, `DEMO_AI_DAILY_LIMIT` |
| Frontend | `VITE_API_BASE_URL` |

Los archivos `.env.example` documentan la configuración de referencia sin incluir credenciales reales.

Consultar [RUNBOOK.md](RUNBOOK.md) para conocer los procedimientos de instalación, configuración y despliegue.

## 14. Arquitectura de pruebas

La estrategia de QA combina pruebas funcionales, integración, concurrencia y verificaciones manuales.

### Testing funcional

- SQLite en memoria mediante SQLAlchemy StaticPool.
- Creación y eliminación de tablas entre casos.
- Sustitución de dependencias mediante dependency overrides.
- Aislamiento respecto de la base de datos de producción.

### Testing de inteligencia artificial

Las llamadas externas se reemplazan mediante mocks controlados para verificar respuestas válidas, respuestas inválidas, excepciones, fallback y presupuesto.

### Testing de concurrencia

PostgreSQL 16 aislado permite verificar:

- Creaciones concurrentes sujetas al límite del catálogo.
- Conflictos de unicidad.
- Reservas simultáneas del presupuesto.
- Persistencia entre conexiones.
- Liberación de bloqueos después de rollback.

### Resultados de referencia

| Validación | Resultado |
|---|---|
| Suite automatizada actual | 123/123 PASS |
| Regresión integral definitiva local | 123/123 PASS |
| Concurrencia PostgreSQL | 7/7 PASS |
| Pruebas funcionales frontend | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión React Router | 44/44 PASS |
| Total de verificaciones frontend, incluyendo regresiones | 116/116 PASS |
| Production build | PASS |

Los resultados de PostgreSQL corresponden a una ejecución anterior validada.

Las pruebas responsive se realizaron mediante emulación de resoluciones en el navegador.

Las verificaciones de timeout utilizaron una simulación controlada de fetch con el cliente HTTP real.

Consultar [TESTING.md](TESTING.md) para conocer los escenarios, procedimientos y resultados detallados.

## 15. Decisiones arquitectónicas

Las siguientes decisiones documentan los principales compromisos técnicos del proyecto.

| ID | Decisión | Justificación | Trade-off |
|---|---|---|---|
| ADR-001 | React + TypeScript + Vite | Frontend desacoplado y tipado | Mantenimiento de contratos |
| ADR-002 | Fetch API | Reducir dependencias | Manejo manual de errores |
| ADR-003 | FastAPI + Pydantic | Validación declarativa y OpenAPI | Dependencia del framework |
| ADR-004 | SQLite local y PostgreSQL en producción | Portabilidad y concurrencia | Diferencias entre motores |
| ADR-005 | IA complementaria | Control determinista de cantidades | Menor autonomía del modelo |
| ADR-006 | Fallback determinista | Resiliencia ante fallos externos | Menor riqueza contextual |
| ADR-007 | Demo sin autenticación | Facilitar evaluación pública | Sin aislamiento individual |
| ADR-008 | Advisory lock transaccional | Proteger capacidad concurrente | Serialización de creaciones |
| ADR-009 | UPSERT condicional | Presupuesto atómico y persistente | SQL específico del motor |
| ADR-010 | SlowAPI en memoria | Simplicidad operativa | Contadores no distribuidos |
| ADR-011 | Proxy headers desactivados | Evitar confiar en direcciones manipuladas | Límites posiblemente compartidos |
| ADR-012 | Creación automática de tablas | Simplificar inicialización | Sin migraciones versionadas |
| ADR-013 | PostgreSQL aislado para testing | Verificar concurrencia real | Infraestructura adicional |
| ADR-014 | Reserva previa sin reembolso | Control conservador del consumo | Intentos fallidos contabilizados |
| ADR-015 | Timeouts diferenciados | Adaptar la espera al tipo de operación | Cancelación limitada al cliente |
| ADR-016 | Identificadores y revisiones de estado | Evitar respuestas obsoletas | Mayor coordinación en frontend |

## 16. Limitaciones arquitectónicas

La arquitectura está orientada a una demostración técnica funcional y a un despliegue de baja complejidad.

Sus principales limitaciones son:

- Ausencia de autenticación y autorización individual.
- Catálogo compartido entre visitantes.
- Presupuesto global de inteligencia artificial.
- Rate limiting no distribuido.
- Identificación limitada del cliente detrás del proxy.
- Ausencia de sincronización en tiempo real entre visitantes.
- Consultas del dashboard sin garantía de instantánea transaccional única.
- Dependencia de servicios externos.
- Ausencia de migraciones versionadas.
- Cancelación HTTP sin garantía de interrupción del servidor.

### Evolución futura

Para evolucionar hacia una arquitectura multiusuario de mayor escala se consideran:

- Autenticación y autorización RBAC.
- Aislamiento de catálogos por usuario u organización.
- Rate limiting distribuido mediante Redis.
- Identificación verificable detrás de proxies.
- Migraciones mediante Alembic.
- Observabilidad y métricas.
- Integración continua.
- Pruebas E2E automatizadas.
- Procesamiento asíncrono de operaciones de larga duración.
- Gestión multisucursal y pronóstico de demanda.

Estas funcionalidades forman parte del roadmap y no se presentan como características implementadas.

## 17. Documentación relacionada

- [README](../README.md)
- [Seguridad y riesgos residuales](SECURITY.md)
- [Integración de inteligencia artificial](AI_USAGE.md)
- [Runbook operativo](RUNBOOK.md)
- [Estrategia de testing](TESTING.md)
