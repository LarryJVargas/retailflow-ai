
# Evidencias visuales — RetailFlow AI

**Versión:** 1.0.0

Este directorio contiene capturas reales de RetailFlow AI obtenidas durante su desarrollo, validación funcional y preparación del release.

Las evidencias documentan las funcionalidades principales, los controles de Demo Mode, la integración de inteligencia artificial, los mecanismos de resiliencia y las actividades de Quality Assurance.

## 1. Interfaz y gestión de inventario

### Dashboard general

Vista consolidada del inventario, indicadores operativos, productos críticos y restricciones del modo demo.

![Dashboard general](Dashboard_general.png)

### Catálogo de productos

Gestión de productos, búsqueda, filtros, estados de inventario e identificación de productos originales protegidos.

![Catálogo de productos](Catalogo_productos.png)

### Formulario de producto

Formulario de gestión de productos con validaciones de entrada y restricciones de negocio.

![Formulario de producto](Formulario_de_producto.png)

### Inventario crítico

Identificación de productos agotados y con bajo stock, incluyendo cantidades sugeridas de reposición.

![Inventario crítico](Inventario_cr%C3%ADtico.png)

## 2. Inteligencia artificial y resiliencia

### Análisis mediante Gemini

Evidencia histórica de la integración con Google Gemini y la generación de recomendaciones de inventario.

Esta captura corresponde a una etapa anterior del desarrollo.

![Análisis Gemini](An%C3%A1lisis_%20Gemini%20_AI.png)

### Análisis determinista — Fallback

Generación de recomendaciones mediante el motor de reglas del backend cuando Gemini no está disponible o se encuentra deshabilitado.

La funcionalidad permite mantener operativo el análisis sin consumir recursos del proveedor externo.

![Análisis fallback](Analisis_Fallback.png)

### Rate limiting

Comportamiento de la interfaz ante una respuesta HTTP 429 durante una prueba controlada en el entorno local.

![Rate limiting](Rate_Limiting.png)

### Timeout Testing

Evidencia de la simulación controlada del cliente HTTP mediante Browser DevTools.

| Operación | Timeout esperado | Tiempo observado | Resultado |
|---|---:|---:|---|
| General API | 90000 ms | 90002 ms | PASS |
| AI Analysis | 120000 ms | 120008 ms | PASS |

![Timeout Testing](Timeout_Testing.png)

La simulación verifica los límites de espera del cliente HTTP, no la latencia real del servidor ni la cancelación de operaciones en el backend.

## 3. Responsive Testing

Las siguientes capturas muestran la adaptación del Dashboard a diferentes dimensiones de viewport mediante emulación en navegador.

| Dispositivo | Viewport CSS | Resolución PNG |
|---|---|---|
| Desktop | 1280 × 800 | 2560 × 1600 |
| Tablet | 768 × 1024 | 1536 × 2048 |
| Mobile | 375 × 812 | 750 × 1624 |

Las imágenes conservan su resolución original de captura.

### Desktop

![Responsive Desktop](Responsive_Desktop.png)

### Tablet

![Responsive Tablet](Responsive_Tablet.png)

### Mobile

![Responsive Mobile](Responsive_Mobile.png)

Las verificaciones responsive se realizaron mediante emulación en navegador y no sobre dispositivos físicos.

Consultar [TESTING.md](../TESTING.md) para conocer la matriz de ejecución y sus resultados.

## 4. Documentación API

### Swagger UI

Documentación interactiva de la API REST mediante OpenAPI y Swagger UI.

Incluye los endpoints de gestión de productos, inventario, reportes, análisis de inteligencia artificial, health check y estado del modo demo.

![Swagger UI](Swagger_UI.png)

## 5. Testing automatizado

### Pytest

Evidencia de la regresión automatizada definitiva local del release v1.0.0: 123/123 pruebas aprobadas.

![Pytest](Pytest.png)

La suite incluye las 7 pruebas de concurrencia PostgreSQL.

### PostgreSQL Concurrency Testing

Evidencia de la ejecución independiente del módulo de concurrencia PostgreSQL: 7/7 pruebas aprobadas.

![PostgreSQL Concurrency Testing](PostgreSQL_Concurrency.png)

Las pruebas de concurrencia verifican la protección de capacidad del catálogo, unicidad de SKU, reservas simultáneas de presupuesto de IA, persistencia y liberación de bloqueos transaccionales.

Consultar [TESTING.md](../TESTING.md) para conocer los resultados de referencia.

## 6. Inventario de evidencias

| Archivo | Categoría | Estado |
|---|---|---|
| Dashboard_general.png | Interfaz | Actualizado |
| Catalogo_productos.png | Interfaz | Actualizado |
| Formulario_de_producto.png | Interfaz | Actualizado |
| Inventario_crítico.png | Inventario | Actualizado |
| Análisis_ Gemini _AI.png | Inteligencia artificial | Histórico |
| Analisis_Fallback.png | Resiliencia | Disponible |
| Rate_Limiting.png | Seguridad | Disponible |
| Timeout_Testing.png | Resiliencia | Disponible |
| Responsive_Desktop.png | Responsive | Disponible |
| Responsive_Tablet.png | Responsive | Disponible |
| Responsive_Mobile.png | Responsive | Disponible |
| Swagger_UI.png | API | Actualizado |
| Pytest.png | Testing automatizado | Actualizado: 123/123 PASS |
| PostgreSQL_Concurrency.png | Concurrencia | Disponible: 7/7 PASS |

## 7. Criterios de evidencia

- Capturas reales de la aplicación y herramientas de testing.
- Formato PNG.
- Conservación de la resolución original.
- Datos ficticios o de demostración.
- Identificación de evidencias históricas.
- Diferenciación entre resultados observados y pendientes.
- Exclusión de credenciales, tokens y datos sensibles.

Las capturas complementan la documentación técnica y no sustituyen los procedimientos reproducibles de testing.

## 8. Documentación relacionada

- [README principal](../../README.md)
- [Testing & Quality Assurance](../TESTING.md)
- [Arquitectura](../ARCHITECTURE.md)
- [Seguridad](../SECURITY.md)
- [Integración de inteligencia artificial](../AI_USAGE.md)
- [Runbook operativo](../RUNBOOK.md)
