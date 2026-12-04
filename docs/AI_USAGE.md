
# AI Usage & Responsible Integration — RetailFlow AI

**Versión:** 1.0.0
**Estado:** Release en preparación.

Este documento describe la integración de inteligencia artificial generativa en RetailFlow AI y el uso de herramientas de IA como asistencia durante el desarrollo y aseguramiento de calidad.

Los controles de esta versión fueron verificados localmente. La validación integral del release en producción permanece pendiente.

## 1. Propósito y principios

RetailFlow AI utiliza inteligencia artificial como una capa complementaria de análisis sobre un sistema determinista de inventario.

La integración se fundamenta en los siguientes principios:

- Las reglas de negocio permanecen bajo control del backend.
- Las cantidades de reposición se calculan de forma determinista.
- Las respuestas generadas se validan antes de entregarse.
- El sistema puede funcionar sin Gemini.
- El consumo de recursos externos debe estar controlado.
- Las credenciales permanecen en el backend.
- Las recomendaciones no ejecutan acciones autónomas.
- El usuario puede identificar el origen del análisis.

La inteligencia artificial aporta contextualización, pero no constituye la fuente de verdad del inventario.

## 2. Casos de uso y responsabilidades

| Funcionalidad | Responsable |
|---|---|
| Consulta del inventario | Backend |
| Identificación de productos críticos | Backend |
| Cálculo de cantidades de reposición | Backend |
| Validación de SKUs | Backend |
| Resumen ejecutivo contextual | Gemini o fallback |
| Priorización de recomendaciones | Gemini o fallback |
| Explicaciones comerciales | Gemini o fallback |
| Validación de recomendaciones | Backend |
| Operaciones CRUD | Backend |
| Control del presupuesto de IA | Backend |

Gemini no dispone de herramientas para:

- Modificar productos o existencias.
- Ejecutar consultas SQL.
- Acceder directamente a PostgreSQL.
- Administrar credenciales.
- Ejecutar compras.
- Alterar las cantidades finales de reposición.

RetailFlow AI es una herramienta de apoyo a la toma de decisiones, no un agente autónomo de abastecimiento.

## 3. Stack y configuración

| Componente | Tecnología |
|---|---|
| Proveedor generativo | Google Gemini API |
| SDK | Google GenAI SDK |
| Lenguaje | Python |
| API | FastAPI |
| Validación | Pydantic |
| Persistencia | SQLAlchemy |
| Base de datos de producción | PostgreSQL |
| Base de datos local | SQLite |
| Testing | Pytest y mocks |

### 3.1. Variables de entorno

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash

RATE_LIMIT_AI=3/minute

DEMO_MODE=true
DEMO_AI_DAILY_LIMIT=10
```

Los valores de Demo Mode representan la configuración objetivo de la demostración pública.

Demo Mode está desactivado por defecto y debe habilitarse explícitamente.

La API key es opcional. Sin una credencial válida configurada, el sistema puede proporcionar análisis deterministas.

El modelo predeterminado es configurable y su disponibilidad depende del proveedor y de la cuenta utilizada.

### 3.2. Configuración del SDK

El cliente Gemini se configura en:

```text
app/services/ai_service.py
```

| Parámetro | Valor |
|---|---|
| `HttpOptions.timeout` | 20000 ms |
| `HttpRetryOptions.attempts` | 1 |
| `response_mime_type` | application/json |
| `temperature` | 0.2 |

Configuración relevante:

```python
client = genai.Client(
    api_key=settings.gemini_api_key,
    http_options=types.HttpOptions(
        timeout=20_000,
        retry_options=types.HttpRetryOptions(
            attempts=1,
        ),
    ),
)
```

La generación utiliza:

```python
config=types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.2,
)
```

El timeout del SDK está configurado en 20 segundos.

El parámetro `attempts=1` contempla un único intento total en la política de reintentos configurada.

La temperatura reducida busca limitar la variabilidad de las respuestas, pero no garantiza determinismo ni exactitud.

Solicitar JSON tampoco garantiza por sí solo el cumplimiento del contrato esperado.

## 4. Arquitectura de integración

```mermaid
flowchart TD
    U[Frontend] --> API[FastAPI]
    API --> RL[Rate limiting]
    RL --> AI[AI Service]

    AI --> DB[(Inventario)]
    DB --> R[Reglas deterministas]

    R --> C{Productos criticos?}
    C -->|No| H[Inventario saludable]
    C -->|Si| K{API key configurada?}

    K -->|No| F[Fallback determinista]
    K -->|Si| B[Reserva de presupuesto]

    B -->|Rechazada| F
    B -->|Autorizada| G[Gemini API]

    G -->|Error| F
    G -->|Respuesta| V[Validacion estructural y semantica]

    V -->|Invalida| F
    V -->|Valida| O[Analisis Gemini]

    H --> RES[Respuesta REST]
    F --> RES
    O --> RES

    RES --> U
```

### Componentes principales

| Archivo | Responsabilidad |
|---|---|
| `app/services/inventory_service.py` | Consulta y clasificación del inventario |
| `app/services/ai_service.py` | Generación, validación y fallback |
| `app/services/ai_budget_service.py` | Reserva persistente de presupuesto |
| `app/models/ai_usage.py` | Modelo de persistencia del consumo |
| `app/schemas/ai.py` | Contratos de entrada y salida generativa |
| `app/routers/ai.py` | Endpoint de análisis |
| `app/routers/demo.py` | Estado público de la demo |
| `app/config.py` | Configuración de la integración |

Consultar [ARCHITECTURE.md](ARCHITECTURE.md) para conocer la arquitectura general.

## 5. Reglas deterministas de inventario

El servicio de análisis obtiene los productos agotados y los productos con stock bajo.

La cantidad sugerida de reposición se calcula mediante:

$$
suggested\_restock = \max(minimum\_stock - stock, 0)
$$

Ejemplos ilustrativos:

| Producto | Stock | Stock mínimo | Reposición |
|---|---:|---:|---:|
| Arroz | 3 | 20 | 17 |
| Leche | 0 | 15 | 15 |
| Agua mineral | 30 | 20 | 0 |

Los productos saludables no requieren recomendaciones de reposición dentro del análisis crítico.

Gemini recibe las cantidades previamente calculadas.

Si una respuesta generativa modifica estas cantidades, se descarta y se utiliza el fallback.

La cantidad final incluida en cada recomendación validada procede del valor calculado por el backend.

## 6. Prompt engineering

El servicio construye un prompt en español a partir de los productos críticos.

### 6.1. Datos enviados

Cada producto se representa mediante los siguientes campos:

| Campo | Descripción |
|---|---|
| `sku` | Identificador del producto |
| `name` | Nombre |
| `category` | Categoría |
| `stock` | Existencias actuales |
| `minimum_stock` | Stock mínimo |
| `suggested_restock` | Reposición calculada |

Ejemplo ilustrativo:

```json
{
  "sku": "DEMO-001",
  "name": "Arroz",
  "category": "Almacén",
  "stock": 3,
  "minimum_stock": 20,
  "suggested_restock": 17
}
```

Los datos se serializan mediante `json.dumps()` y se incorporan al prompt.

No se incluye el precio del producto en el payload actual.

### 6.2. Instrucciones

La estrategia de prompting solicita al modelo:

1. Respetar exactamente las cantidades calculadas.
2. Utilizar exclusivamente los SKUs proporcionados.
3. Asignar una prioridad permitida a cada producto.
4. Proporcionar una breve explicación comercial.
5. Generar un resumen ejecutivo de una o dos oraciones.
6. Devolver únicamente un objeto JSON.

Las instrucciones complementan las validaciones posteriores, pero no constituyen una barrera de seguridad suficiente.

## 7. Contratos y validación de respuestas

La respuesta de Gemini se considera información no confiable hasta completar las validaciones del backend.

### 7.1. Contrato generativo

Ejemplo ilustrativo de respuesta solicitada:

```json
{
  "summary": "El inventario requiere reposición prioritaria.",
  "recommendations": [
    {
      "sku": "DEMO-001",
      "explanation": "El stock disponible es insuficiente.",
      "priority": "HIGH",
      "suggested_quantity": 17
    }
  ]
}
```

La respuesta se procesa mediante:

```python
parsed_data = json.loads(response.text or "")
validated_gemini = GeminiRawResponse.model_validate(parsed_data)
```

### 7.2. Validación estructural

Los esquemas se definen en:

```text
app/schemas/ai.py
```

| Campo | Restricción |
|---|---|
| `summary` | String de 1 a 2000 caracteres |
| `recommendations` | Lista requerida en la respuesta generativa |
| `sku` | String de 1 a 50 caracteres |
| `explanation` | String de 1 a 1000 caracteres |
| `priority` | CRITICAL, HIGH, MEDIUM o LOW |
| `suggested_quantity` | Entero no negativo |

Los esquemas permiten detectar campos requeridos ausentes, valores incompatibles y restricciones incumplidas.

No se utiliza un modo de validación estricta global de tipos ni se garantiza el rechazo de todos los campos adicionales.

Las restricciones de longitud tampoco constituyen una evaluación de la calidad del contenido textual.

### 7.3. Validación semántica

El backend verifica:

- Que cada SKU pertenezca al inventario crítico enviado.
- Que no existan recomendaciones duplicadas.
- Que cada cantidad coincida con `suggested_restock`.
- Que se cubran todos los productos críticos.

| Inconsistencia | Comportamiento |
|---|---|
| JSON inválido | Fallback |
| Esquema incompatible | Fallback |
| SKU desconocido | Fallback |
| SKU duplicado | Fallback |
| Cantidad incorrecta | Fallback |
| Cobertura incompleta | Fallback |
| Prioridad no permitida | Fallback |
| Respuesta válida | Análisis Gemini |

La respuesta generativa completa se descarta cuando se detecta una inconsistencia.

No se mezclan recomendaciones generativas inválidas con recomendaciones de fallback.

### 7.4. Alcance de las validaciones

Las validaciones garantizan determinadas propiedades verificables de las recomendaciones.

No verifican exhaustivamente:

- La exactitud de todas las afirmaciones textuales.
- La pertinencia comercial de las explicaciones.
- La correspondencia de la prioridad generada con las reglas del fallback.
- La calidad lingüística del resumen.
- La ausencia de contenido influenciado por prompt injection.

Gemini puede asignar cualquiera de las cuatro prioridades admitidas por el esquema.

## 8. Fallback determinista

El fallback genera recomendaciones utilizando exclusivamente datos del inventario y reglas locales.

### 8.1. Condiciones de activación

| Condición | Resultado |
|---|---|
| Inventario sin productos críticos | Respuesta saludable determinista |
| API key ausente o vacía | Fallback |
| Presupuesto agotado | Fallback |
| Presupuesto configurado en cero | Fallback |
| Error de reserva | Fallback |
| Base de datos no compatible con la reserva | Fallback |
| Excepción del SDK | Fallback |
| Error del proveedor | Fallback |
| JSON inválido | Fallback |
| Incumplimiento de esquemas | Fallback |
| Inconsistencia semántica | Fallback |

El fallback depende de que el backend y los datos necesarios estén disponibles.

No constituye una garantía de recuperación ante cualquier fallo de infraestructura.

### 8.2. Reglas de prioridad

| Condición | Prioridad |
|---|---|
| `stock == 0` | CRITICAL |
| `stock > 0` y ratio menor o igual a 0.5 | HIGH |
| `stock > 0` y ratio superior a 0.5 | MEDIUM |

El ratio se calcula mediante:

```python
ratio = (
    item.stock / item.minimum_stock
    if item.minimum_stock > 0
    else 1.0
)
```

Las reglas se aplican exclusivamente a los productos incluidos en el inventario crítico.

La prioridad LOW está contemplada por el esquema y el ordenamiento, pero no se asigna mediante las reglas actuales del fallback.

### 8.3. Ordenamiento

Las recomendaciones deterministas se ordenan por prioridad:

```text
CRITICAL → HIGH → MEDIUM → LOW
```

Las recomendaciones generativas válidas conservan el orden recibido del modelo.

### 8.4. Ejemplos

| Stock | Stock mínimo | Reposición | Prioridad fallback |
|---:|---:|---:|---|
| 0 | 20 | 20 | CRITICAL |
| 5 | 20 | 15 | HIGH |
| 10 | 20 | 10 | HIGH |
| 15 | 20 | 5 | MEDIUM |

El caso de stock exactamente igual al 50% del mínimo pertenece a HIGH.

## 9. Contrato de respuesta de la API

Endpoint:

```http
POST /ai/analyze-inventory
```

El contrato final se define mediante `InventoryAnalysisResponse`.

| Campo | Descripción |
|---|---|
| `source` | gemini o fallback |
| `model_used` | Modelo utilizado o null |
| `summary` | Resumen del análisis |
| `total_critical_products` | Cantidad de productos críticos |
| `recommendations` | Recomendaciones validadas |

Ejemplo ilustrativo de fallback:

```json
{
  "source": "fallback",
  "model_used": null,
  "summary": "Análisis determinista generado por motor de reglas del sistema para 1 productos en estado crítico.",
  "total_critical_products": 1,
  "recommendations": [
    {
      "sku": "DEMO-001",
      "explanation": "Stock insuficiente. Reposición recomendada.",
      "priority": "HIGH",
      "suggested_quantity": 17
    }
  ]
}
```

Los textos del ejemplo son ilustrativos.

Cuando no existen productos críticos, el servicio devuelve:

- `source`: fallback.
- `model_used`: null.
- `total_critical_products`: 0.
- `recommendations`: lista vacía.
- Un resumen indicando que el inventario está saludable.

Esta respuesta no requiere una llamada a Gemini.

## 10. Control de consumo

La aplicación incorpora dos mecanismos independientes:

| Control | Configuración objetivo |
|---|---|
| Rate limiting de análisis | 3 solicitudes por minuto |
| Presupuesto diario de Gemini | 10 intentos |
| Renovación del presupuesto | 00:00 UTC |
| Persistencia del presupuesto | Base de datos |
| Presupuesto agotado | Fallback |

El rate limiting controla la frecuencia de solicitudes al endpoint.

El presupuesto diario controla las reservas de intentos de generación externa cuando Demo Mode está activo.

Los visitantes comparten el presupuesto global.

No existe una cuota individual por usuario o sesión.

### 10.1. Persistencia

El modelo `AIUsage` utiliza la tabla `ai_usage`.

```mermaid
erDiagram
    AI_USAGE {
        date usage_date PK
        integer request_count
    }
```

| Campo | Responsabilidad |
|---|---|
| `usage_date` | Fecha UTC del consumo |
| `request_count` | Intentos reservados |

La clave primaria identifica un contador por fecha.

Los registros permanecen almacenados mientras se conserve la base de datos.

No se requiere una tarea programada para renovar el presupuesto.

### 10.2. Reserva atómica

El servicio:

```text
app/services/ai_budget_service.py
```

utiliza un UPSERT condicional compatible con PostgreSQL y SQLite.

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

La operación permite crear el contador diario o incrementarlo cuando existe presupuesto disponible.

El servicio confirma la reserva mediante `commit()` antes de invocar Gemini.

Si no se obtiene un resultado de la reserva, no se autoriza la generación.

Ante un error de SQLAlchemy, se realiza rollback y se rechaza la reserva.

### 10.3. Comportamiento según configuración

| Configuración | Comportamiento |
|---|---|
| Demo Mode desactivado | No se aplica el presupuesto diario |
| Demo Mode activo y límite mayor que cero | Reserva persistente |
| Demo Mode activo y límite igual a cero | Reserva rechazada |
| Motor de base de datos no compatible | Reserva rechazada en modo demo |

El rate limiting permanece como mecanismo independiente.

### 10.4. Concurrencia

Cuando dos solicitudes intentan utilizar el último intento disponible, el UPSERT condicional permite que solamente una reserva tenga éxito.

```mermaid
flowchart TD
    A[Solicitud A] --> DB[Reserva atomica]
    B[Solicitud B] --> DB

    DB --> R[Reserva autorizada]
    DB --> X[Reserva rechazada]

    R --> G[Gemini]
    X --> F[Fallback]
```

Las garantías concurrentes del presupuesto fueron verificadas mediante pruebas de integración PostgreSQL 16.

## 11. Política de contabilización

La reserva se realiza inmediatamente antes de ejecutar `generate_content()`.

| Escenario | Consume presupuesto en modo demo |
|---|---|
| Generación exitosa | Sí |
| Generación fallida después de reservar | Sí |
| Respuesta inválida después de reservar | Sí |
| Timeout del proveedor después de reservar | Sí |
| Resultado descartado por el frontend | Sí, si se reservó |
| Inventario sin productos críticos | No |
| API key ausente o vacía | No |
| Presupuesto agotado | No |
| Reserva rechazada | No |
| Consulta de estado demo | No |
| Operaciones CRUD | No |
| Fallback sin reserva previa | No |

Los intentos reservados no se reembolsan.

Esta decisión evita asumir que una solicitud fallida no consumió recursos del proveedor.

También implica que un fallo ocurrido después de confirmar la reserva puede consumir presupuesto aunque no se obtenga una respuesta generativa.

### Limitaciones económicas

El presupuesto no representa:

- Un límite monetario garantizado.
- Un contador exacto de tokens.
- Un contador exacto de solicitudes HTTP internas.
- Una garantía de facturación máxima.
- Una cuota individual por visitante.

Las cuotas y los controles de facturación del proveedor deben supervisarse de manera independiente.

## 12. Resiliencia y timeouts

La integración utiliza diferentes límites de espera según la capa.

| Capa | Timeout configurado |
|---|---|
| SDK Gemini | 20 segundos |
| Cliente HTTP general del frontend | 90 segundos |
| Análisis de IA desde el frontend | 120 segundos |

El SDK utiliza una política de un intento total, sin reintentos automáticos adicionales configurados.

El timeout del SDK no debe interpretarse como una garantía de duración máxima de toda la operación del backend.

El tiempo total puede incluir consultas de inventario, reserva de presupuesto, procesamiento y otros componentes de infraestructura.

El frontend utiliza `AbortSignal.timeout()` para limitar su espera.

Un timeout del navegador no garantiza la cancelación de la operación del servidor ni el reembolso del presupuesto.

### Manejo de errores

Los errores de generación se registran mediante mensajes de diagnóstico.

El servicio registra el tipo de excepción sin incluir deliberadamente el contenido completo de la excepción o las credenciales.

Las inconsistencias semánticas pueden registrar los SKUs involucrados y las cantidades comparadas.

No deben utilizarse datos sensibles como identificadores de productos.

## 13. Transparencia en el frontend

El frontend identifica el origen del análisis mediante `source`.

| Valor | Interpretación |
|---|---|
| `gemini` | Resultado generativo validado |
| `fallback` | Resultado determinista |

Un resultado fallback no representa necesariamente un error.

Puede ser el comportamiento esperado ante restricciones de consumo, ausencia de credenciales o indisponibilidad externa.

### Estado del presupuesto

```http
GET /demo/status
```

El estado público permite comunicar:

- Activación de Demo Mode.
- Presupuesto diario.
- Intentos utilizados.
- Intentos restantes.
- Renovación en horario UTC.
- Restricciones del catálogo.

El frontend informa también sobre la disponibilidad del análisis determinista.

El endpoint no expone la API key ni confirma que Gemini esté configurado o disponible.

Por ejemplo, mostrar diez intentos restantes no garantiza que puedan realizarse diez generaciones exitosas.

Los valores representan el estado observado en el momento de la consulta.

La autorización definitiva se realiza mediante la reserva atómica del backend.

### Consistencia del análisis

El frontend invalida resultados de análisis después de operaciones CRUD exitosas y actualizaciones manuales del inventario.

También puede descartar respuestas que correspondan a una revisión anterior del inventario observado por el cliente.

Estos mecanismos no proporcionan sincronización en tiempo real entre visitantes.

Descartar una respuesta no devuelve el presupuesto reservado.

## 14. Seguridad, privacidad y uso responsable

### 14.1. Credenciales

La API key de Gemini se configura exclusivamente en el backend.

No debe almacenarse en:

- Código fuente.
- Repositorios públicos.
- Variables VITE_.
- Documentación.
- Capturas de pantalla.
- Respuestas públicas de la API.

### 14.2. Datos enviados al proveedor

El payload contiene información necesaria para contextualizar el inventario crítico.

Los campos enviados son SKU, nombre, categoría, stock, stock mínimo y cantidad sugerida de reposición.

Aunque estos campos están destinados a datos ficticios, los visitantes pueden introducir texto arbitrario.

Por este motivo, no deben introducirse datos personales, credenciales, información comercial confidencial ni datos reales de clientes.

Los productos de prueba son compartidos entre visitantes.

### 14.3. Prompt injection

Los nombres, categorías y otros campos de texto pueden contener instrucciones no deseadas.

Los controles implementados incluyen:

- Restricciones de longitud.
- Validación estructural.
- Validación semántica.
- Verificación de SKUs.
- Verificación de cantidades.
- Ausencia de herramientas de ejecución autónoma.
- Separación entre análisis y operaciones CRUD.
- Fallback ante inconsistencias detectadas.

Estos controles reducen determinados riesgos, pero no eliminan completamente la posibilidad de prompt injection.

No existe una auditoría exhaustiva de seguridad generativa.

Las recomendaciones deben interpretarse como asistencia y no como decisiones comerciales garantizadas.

Consultar [SECURITY.md](SECURITY.md) para conocer el modelo de amenazas.

## 15. Testing y evidencias

La estrategia de testing utiliza mocks para simular respuestas y errores del proveedor sin depender de solicitudes reales a Gemini.

### 15.1. Pruebas automatizadas

| Módulo | Casos recolectados |
|---|---:|
| `test_ai.py` | 11 |
| `test_ai_budget.py` | 13 |
| `test_ai_schema_validation.py` | 14 |
| Total de estos módulos | 38 |

Estos módulos forman parte de la suite general de 123 pruebas automatizadas aprobadas.

Las pruebas de concurrencia PostgreSQL y rate limiting se contabilizan en módulos independientes.

La regresión integral definitiva local obtuvo 123/123 pruebas aprobadas.

### 15.2. Escenarios cubiertos

| Escenario | Resultado esperado |
|---|---|
| Respuesta generativa válida | source=gemini |
| JSON inválido | source=fallback |
| SKU inexistente | source=fallback |
| Cantidad inconsistente | source=fallback |
| Error del proveedor | source=fallback |
| API key ausente | source=fallback |
| Inventario saludable | Resultado determinista |
| Presupuesto agotado | Fallback sin nueva generación |
| Límite diario igual a cero | Reserva rechazada |
| Cambio de fecha UTC | Nuevo presupuesto diario |
| Reserva concurrente | Respeto del límite |
| Prioridad inválida | Error de validación |
| Cantidad negativa | Error de validación |
| Longitud inválida | Error de validación |

### 15.3. Validación PostgreSQL

El módulo `test_postgres_concurrency.py` incluye tres escenarios directamente relacionados con el presupuesto de IA:

- Reservas simultáneas sujetas al límite diario.
- Creación concurrente del contador diario.
- Persistencia entre conexiones independientes.

Estos escenarios forman parte de las siete pruebas PostgreSQL aprobadas en la ejecución de referencia.

```text
7 passed
```

### 15.4. Validación manual del frontend

Se verificaron localmente:

- Análisis determinista del inventario crítico.
- Cantidades sugeridas de reposición.
- Presupuesto sin cambios cuando no existe API key.
- Manejo de HTTP 429.
- Recuperación después del rate limiting.
- Invalidación del análisis después de cambios.
- Descarte de respuestas obsoletas.
- Manejo de errores de conexión.
- Timeout del cliente HTTP.

Estas verificaciones forman parte de los resultados generales del frontend:

| Validación | Resultado |
|---|---|
| Pruebas funcionales | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión React Router | 44/44 PASS |
| Total de verificaciones frontend, incluyendo regresiones | 116/116 PASS |
| Production build | PASS |

Los timeouts fueron comprobados mediante una simulación controlada de fetch utilizando el cliente HTTP real.

Las verificaciones responsive se realizaron mediante emulación de resoluciones en el navegador.

### 15.5. Alcance de las evidencias

Las pruebas automatizadas y manuales no representan:

- Una evaluación formal de calidad textual.
- Una medición de precisión predictiva.
- Una auditoría de seguridad generativa.
- Un benchmark de rendimiento de Gemini.
- Una garantía de disponibilidad del proveedor.

Consultar [TESTING.md](TESTING.md) para conocer la estrategia completa.

### 15.6. Validación controlada de IA en producción

**Fecha:** 2026-12-04.

Se ejecutó una única solicitud autorizada a POST /ai/analyze-inventory, sin reintentos ni agotamiento deliberado del presupuesto.

| Indicador | Resultado |
|---|---|
| HTTP | 200 |
| Origen | fallback |
| model_used | null |
| Productos críticos | 9 |
| Recomendaciones | 9/9 válidas |
| Prioridad CRITICAL | 4 |
| Prioridad HIGH | 4 |
| Prioridad MEDIUM | 1 |
| Presupuesto antes | 1/10 consumidos |
| Presupuesto después | 2/10 consumidos |
| Presupuesto restante observado | 8/10 |
| Rate limit observado | 3/minute |
| Duración observada | 27.561 segundos |

Las cantidades sugeridas y las prioridades se conciliaron con el inventario observado y las reglas deterministas de la sección 8.

La primera validación externa omitía la prioridad MEDIUM. La revisión posterior del código, esquema y documentación confirmó que MEDIUM era válida para el producto correspondiente.

No fue necesario repetir la solicitud de IA.

El resultado confirma la disponibilidad y consistencia del fallback en el escenario evaluado. No confirma una generación exitosa de Gemini.

El cambio observado en el presupuesto es compatible con la política de contabilización de intentos, pero el contador es compartido y no identifica por sí solo la causa del fallback.

Los logs históricos registraron ServerError durante el análisis de Gemini, seguido del fallback determinista. La causa raíz del proveedor no fue determinada.

No se modificaron productos durante el análisis. La conciliación posterior confirmó los 14 SKUs originales y la consistencia de los 9 productos críticos comparados.

Los permisos efectivos, RLS y los demás controles de ai_usage se conciliaron en SEC-02 dentro del alcance documentado.

## 16. Desactivación controlada de Gemini

En la versión que incorpora el servicio de presupuesto, puede impedirse la autorización de nuevas generaciones mediante:

```env
DEMO_MODE=true
DEMO_AI_DAILY_LIMIT=0
```

El fallback continúa disponible mientras el backend y los datos necesarios funcionen.

Esta configuración puede utilizarse durante:

- Incidentes del proveedor.
- Problemas de cuota.
- Restricciones temporales de consumo.
- Pruebas funcionales.
- Mantenimiento.

Los cambios requieren reiniciar o desplegar nuevamente el backend.

La configuración no cancela solicitudes previamente autorizadas.

Cuando Demo Mode está desactivado, el límite diario no se aplica.

Ante una credencial comprometida, debe revocarse o rotarse directamente desde el proveedor.

Consultar [RUNBOOK.md](RUNBOOK.md) para conocer los procedimientos operativos.

## 17. Uso de IA durante el desarrollo

Además de integrar Gemini como funcionalidad de la aplicación, se utilizaron herramientas de inteligencia artificial como asistencia durante el desarrollo.

| Herramienta | Aplicación |
|---|---|
| ChatGPT | Planificación, revisión técnica y documentación |
| Antigravity IDE | Asistencia durante la implementación |

### Actividades asistidas

- Análisis de requisitos.
- Diseño de arquitectura.
- Propuestas de implementación.
- Generación y revisión de código.
- Identificación de casos límite.
- Diseño de pruebas automatizadas.
- Diagnóstico de errores.
- Revisión de riesgos técnicos.
- Documentación.
- Preparación de procedimientos operativos.

Las propuestas generadas mediante IA deben evaluarse considerando los requisitos, el código existente y las restricciones reales del entorno.

La asistencia mediante IA no sustituye la responsabilidad técnica del desarrollador.

## 18. Validación humana

```mermaid
flowchart TD
    A[Requisito o problema] --> B[Propuesta asistida por IA]
    B --> C[Revision tecnica]
    C --> D[Implementacion]
    D --> E[Pruebas]

    E --> F{Resultado satisfactorio?}
    F -->|No| G[Diagnostico y correccion]
    G --> C

    F -->|Si| H[Validacion]
    H --> I[Documentacion]
```

El proceso de desarrollo incorpora:

- Ejecución local de la aplicación.
- Validación de endpoints mediante Swagger UI.
- Pruebas automatizadas con Pytest.
- Pruebas negativas y de valores límite.
- Pruebas de concurrencia PostgreSQL.
- Inspección de logs de Render.
- Verificación de proxy headers.
- Compilación del frontend.
- Pruebas funcionales manuales.
- Revisión de cambios mediante Git.

La aprobación de una prueba aporta evidencia sobre el escenario ejecutado, pero no garantiza la ausencia de defectos en toda la implementación.

## 19. Decisiones técnicas y trade-offs

| Decisión | Beneficio | Limitación |
|---|---|---|
| IA complementaria | Control de reglas de negocio | Menor autonomía |
| Cantidades deterministas | Consistencia matemática | Menor flexibilidad generativa |
| Temperatura reducida | Menor variabilidad esperada | No garantiza determinismo |
| Validación semántica | Detecta inconsistencias verificables | No valida toda afirmación textual |
| Fallback | Reduce dependencia externa | Menor contextualización |
| Presupuesto persistente | Control global de intentos | Recursos compartidos |
| Reserva atómica | Control concurrente | Dependencia de la base de datos |
| Intentos sin reembolso | Política conservadora | Menor disponibilidad tras fallos |
| Un intento por generación | Reduce reintentos y consumo | Menor recuperación ante errores transitorios |
| Renovación UTC | Simplifica persistencia | Diferencia respecto al horario local |
| Mocks | Reproducibilidad y ahorro de cuota | No sustituyen pruebas reales |
| Validación humana | Evaluación técnica | Requiere revisión y pruebas |

## 20. Limitaciones y roadmap

### Limitaciones actuales

- Dependencia de disponibilidad y cuotas de Gemini.
- Posibilidad de explicaciones textuales incorrectas.
- Riesgo residual de prompt injection.
- Presupuesto compartido entre visitantes.
- Ausencia de aislamiento individual.
- Ausencia de medición exacta de tokens y costos.
- Ausencia de evaluación automatizada de calidad textual.
- Ausencia de proveedores alternativos.
- Ausencia de versionado formal de prompts.
- Ausencia de predicción estadística de demanda.
- Ausencia de auditoría exhaustiva de seguridad generativa.

### Roadmap

- [ ] Versionado de prompts.
- [ ] Datasets reproducibles de evaluación.
- [ ] Evaluación automatizada de respuestas.
- [ ] Pruebas específicas de prompt injection.
- [ ] Métricas de latencia y errores.
- [ ] Seguimiento de tokens y costos.
- [ ] Observabilidad de solicitudes generativas.
- [ ] Configuración de proveedores alternativos.
- [ ] Presupuestos individuales.
- [ ] Análisis histórico del inventario.
- [ ] Pronóstico predictivo de demanda.

Estas funcionalidades no se presentan como implementadas.

## 21. Documentación relacionada

- [README](../README.md)
- [Arquitectura del sistema](ARCHITECTURE.md)
- [Seguridad y riesgos residuales](SECURITY.md)
- [Runbook operativo](RUNBOOK.md)
- [Estrategia de testing](TESTING.md)

## Evidencia final de presupuesto persistente — 10.9.8

Fecha: 2026-12-04.

### SM-13: análisis controlado en producción

| Control | Resultado |
|---|---|
| Solicitudes autorizadas | 1 |
| HTTP | 200 |
| source | fallback |
| model_used | null |
| Productos críticos | 9 |
| Recomendaciones válidas | 9/9 |
| Prioridades | 4 CRITICAL, 4 HIGH, 1 MEDIUM |
| Presupuesto anterior | 1/10 |
| Presupuesto posterior | 2/10 |
| Límite de frecuencia observado | 3/minute |
| Solicitudes adicionales de IA | 0 |

El primer validador omitía MEDIUM. La respuesta se reconcilió offline con el código, el esquema y las reglas deterministas; no se repitió la solicitud.

A las 03:54:40.077300406 UTC los logs registraron una excepción ServerError durante el análisis de Gemini. El backend activó el fallback determinista y respondió HTTP 200.

El resultado confirma el contrato de fallback. No confirma una generación exitosa de Gemini. La causa raíz del ServerError no fue determinada.

### Persistencia en PostgreSQL

SQL-14 y SQL-15 confirmaron un registro para usage_date=2026-12-04, con request_count=2.

La inspección SQL se realizó a las 05:29:01 UTC aproximadamente, en una transacción de solo lectura.

El responsable confirmó mediante logs un reinicio natural entre SM-13 y la inspección SQL. El timestamp exacto y el extracto correspondiente no están incorporados al registro de evidencias.

La persistencia queda conciliada dentro del alcance de la evidencia operativa, el almacenamiento PostgreSQL y las pruebas históricas entre sesiones independientes.

No se provocó un reinicio ni se consumió otra reserva para comprobarlo.

La reserva se realiza de manera atómica y se confirma antes de invocar al proveedor. Un fallo posterior a la reserva no implica reembolso.

### Restricciones y aceptación

SEC-02 queda técnicamente cerrado dentro del alcance evaluado. RLS y permisos efectivos de ai_usage fueron inspeccionados mediante SQL de solo lectura.

El presupuesto de 10 reservas diarias es compartido y se reinicia lógicamente según la fecha UTC. No garantiza disponibilidad individual, un número equivalente de generaciones exitosas ni un límite monetario.

El responsable aceptó los riesgos RR-05, RR-08, RR-11 y RR-13 exclusivamente para una demostración pública con datos ficticios.

No se desactivará el presupuesto persistente para recuperar disponibilidad. Cualquier recuperación deberá conservar los controles de v1.0.0.

## Decisión E.4 — alcance de IA

GO condicionado para portfolio, limitado a la evidencia del contrato de fallback y presupuesto persistente. No acredita generación exitosa de Gemini ni límite monetario garantizado. Se mantienen las restricciones y riesgos aceptados.
