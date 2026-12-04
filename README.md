
# RetailFlow AI — Intelligent Inventory Management

![Version](https://img.shields.io/badge/Version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql)
![Gemini](https://img.shields.io/badge/Google-Gemini_AI-8E24AA?logo=google)
![Tests](https://img.shields.io/badge/Pytest-123%2F123_passed-brightgreen?logo=pytest)
![Frontend QA](https://img.shields.io/badge/Frontend_QA-116%2F116_passed-brightgreen)

**RetailFlow AI** es una aplicación Full Stack de gestión inteligente de inventario y optimización de abastecimiento para el sector retail.

Combina reglas de negocio deterministas con inteligencia artificial generativa para identificar productos críticos, calcular cantidades de reposición y generar recomendaciones operativas contextualizadas.

El proyecto integra desarrollo frontend y backend, persistencia relacional, inteligencia artificial, controles de concurrencia, seguridad defensiva y aseguramiento de calidad de software.

## Demo online

| Recurso | Enlace |
|---|---|
| Aplicación web | [Live Demo](https://retailflow-ai-steel.vercel.app) |
| API REST | [Swagger UI](https://retailflow-ai-api.onrender.com/docs) |
| Documentación API | [ReDoc](https://retailflow-ai-api.onrender.com/redoc) |
| Estado del backend | [Health Check](https://retailflow-ai-api.onrender.com/health) |

> El backend utiliza una instancia gratuita de Render. La primera solicitud después de un período de inactividad puede experimentar una demora debido al cold start.

> **Estado de v1.0.0:** demo disponible y smoke testing de producción ejecutado con alcance controlado. La regresión local, el frontend desplegado, el CRUD temporal y el análisis fallback cuentan con evidencia de validación. SEC-02 quedó técnicamente cerrado dentro del alcance y se aceptaron los 18 riesgos residuales. El Quality Gate técnico concluyó con GO condicionado para demostración pública de portfolio.

## Problema de negocio

La gestión de inventarios en comercios minoristas presenta desafíos relacionados con los faltantes de productos (stockout) y el exceso de mercadería (sobrestock).

RetailFlow AI aborda principalmente la detección de faltantes y la priorización de reposiciones mediante indicadores operativos, reglas de negocio y análisis contextual asistido por IA.

Las cantidades sugeridas se calculan en el backend:

$$
suggested\_restock = \max(minimum\_stock - stock, 0)
$$

Gemini complementa las reglas deterministas con explicaciones y recomendaciones priorizadas, sin modificar directamente el inventario.

## Funcionalidades principales

### Gestión de productos

- Operaciones CRUD mediante API REST.
- Validación de SKUs únicos.
- Búsqueda por nombre o SKU.
- Filtros por categoría y estado de inventario.
- Validaciones de campos y límites numéricos.
- Manejo contextual de errores HTTP.

### Dashboard e inventario

- Indicadores de productos totales, saludables, con bajo stock y agotados.
- Identificación de productos críticos.
- Cálculo automático de cantidades de reposición.
- Exportación de reportes CSV.

### Inteligencia artificial

- Integración con Google Gemini API.
- Resumen ejecutivo del inventario crítico.
- Recomendaciones de reposición priorizadas.
- Validación estructural y semántica de respuestas.
- Rechazo de SKUs inventados y cantidades inconsistentes.
- Fallback determinista ante errores, falta de credenciales o presupuesto agotado.

### Experiencia de usuario

- Interfaz responsive para desktop, tablet y móvil.
- Navegación SPA con persistencia de la vista al recargar.
- Formularios con validaciones y estados de carga.
- Prevención de operaciones duplicadas.
- Confirmación de operaciones destructivas.
- Invalidación de análisis obsoletos.
- Visualización de restricciones del modo demo.

## Capturas de pantalla

### Dashboard de inventario

![Dashboard](docs/screenshots/Dashboard_general.png)

### Catálogo de productos

![Catálogo](docs/screenshots/Catalogo_productos.png)

### Inventario crítico

![Inventario crítico](docs/screenshots/Inventario_cr%C3%ADtico.png)

### Análisis inteligente con Gemini

![Gemini AI](docs/screenshots/An%C3%A1lisis_%20Gemini%20_AI.png)

### Evidencias adicionales

- [Formulario de producto](docs/screenshots/Formulario_de_producto.png)
- [Swagger UI](docs/screenshots/Swagger_UI.png)
- [Ejecución de pruebas](docs/screenshots/Pytest.png)

## Stack tecnológico

| Capa | Tecnologías |
|---|---|
| Frontend | React 18, TypeScript, Vite, React Router 7 |
| UI | Tailwind CSS, Lucide React |
| Cliente HTTP | Fetch API |
| Backend | Python 3.12, FastAPI, Uvicorn |
| ORM | SQLAlchemy |
| Validación | Pydantic v2, Pydantic Settings |
| Base de datos local | SQLite |
| Base de datos de producción | PostgreSQL / Supabase |
| Inteligencia artificial | Google GenAI SDK, Gemini API |
| Rate limiting | SlowAPI |
| Testing | Pytest, HTTPX, unittest.mock |
| Pruebas de concurrencia | PostgreSQL 16, Docker |
| Hosting | Vercel, Render |
| Control de versiones | Git, GitHub |

## Arquitectura

```mermaid
flowchart TD
    U[Usuario] --> F[React + TypeScript / Vercel]
    F -->|HTTPS / REST| A[FastAPI / Render]

    A --> R[Routers REST]
    R --> D[Demo Protection]
    R --> I[Inventory Service]
    R --> AI[AI Service]
    R --> CSV[Report Service]

    D --> DB[(SQLite local / PostgreSQL producción)]
    I --> DB
    CSV --> DB

    AI --> I
    AI --> B[AI Budget Service]
    B --> DB
    AI -->|Intento autorizado| G[Google Gemini API]

    G --> V[Validación de respuesta]
    V -->|Respuesta válida| RES[Recomendaciones]
    V -->|Respuesta inválida| FB[Fallback determinista]
    G -->|Error| FB
    AI -->|Sin presupuesto o credenciales| FB
    FB --> RES
```

El frontend consume la API mediante una URL configurable. El backend concentra las reglas de negocio, la validación, el acceso a datos y la integración con servicios externos.

La arquitectura utiliza SQLite para desarrollo local y PostgreSQL mediante Supabase para producción.

Más información en [ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Modo demo público

La versión 1.0.0 incorpora un modo demo configurable para proteger los datos originales y limitar el consumo de recursos.

| Control | Configuración de referencia |
|---|---|
| Productos originales protegidos | 14 SKUs |
| Capacidad máxima del catálogo | 50 productos |
| Espacios iniciales disponibles | 36 |
| Presupuesto diario de Gemini | 10 intentos |
| Reinicio del presupuesto | 00:00 UTC |
| Fallback determinista | Disponible |
| Autenticación | No requerida |
| Catálogo | Compartido entre visitantes |

Cuando el modo demo está activo, los visitantes pueden crear, editar y eliminar productos de prueba, sujetos a las restricciones del sistema.

Los productos originales están protegidos contra modificaciones y eliminaciones a través de la API.

El endpoint `GET /demo/status` informa las restricciones, la ocupación del catálogo y el presupuesto disponible mediante una respuesta sin almacenamiento en caché.

**No ingresar información personal, confidencial ni datos comerciales reales en la demostración pública.**

## Seguridad y resiliencia

### Protección de recursos

- Restricción de unicidad de SKU en la base de datos.
- Protección de productos originales y SKUs reservados.
- Capacidad máxima configurable del catálogo.
- Validación de entradas mediante Pydantic.
- Rechazo de valores numéricos fuera de rango y precios no finitos.
- Rechazo de valores null explícitos en actualizaciones parciales.

### Control de concurrencia

En PostgreSQL, el sistema utiliza un advisory lock transaccional para serializar las creaciones sujetas al límite del catálogo.

El presupuesto diario de IA utiliza un UPSERT condicional y atómico para evitar superar el límite ante solicitudes simultáneas.

Ambos mecanismos fueron verificados mediante pruebas de integración contra PostgreSQL 16.

SQLite se utiliza para desarrollo y pruebas funcionales, sin atribuirle las mismas garantías de concurrencia del catálogo.

### Rate limiting

| Operación | Límite predeterminado |
|---|---|
| Creación y actualización | 10/minute |
| Eliminación | 5/minute |
| Análisis de IA | 3/minute |

El backend utiliza la dirección ASGI del cliente y no confía directamente en encabezados X-Forwarded-For proporcionados por el usuario.

En Render se deshabilitó el procesamiento de proxy headers después de detectar que podían manipularse las direcciones reenviadas.

Como consecuencia, los visitantes pueden compartir los límites de frecuencia asociados al proxy local.

Los contadores de SlowAPI se almacenan en memoria y se reinician con el proceso.

### Resiliencia del frontend

- Timeout general de 90 segundos.
- Timeout de análisis de IA de 120 segundos.
- Manejo de errores de conexión y respuestas HTTP.
- Interpretación del encabezado Retry-After.
- Prevención de envíos duplicados.
- Descarte de respuestas de análisis obsoletas.

Los timeouts cancelan la espera del cliente, pero no garantizan la interrupción del procesamiento en el servidor.

### Credenciales y CORS

Las credenciales se almacenan en variables de entorno del backend. La clave de Gemini no se incluye en el frontend.

Los orígenes CORS se configuran mediante una allowlist. CORS no sustituye la autenticación ni impide solicitudes HTTP directas.

Más información en [SECURITY.md](docs/SECURITY.md).

## Estrategia de inteligencia artificial

El análisis sigue un enfoque híbrido:

1. Identificar productos críticos.
2. Calcular cantidades de reposición mediante reglas deterministas.
3. Verificar la disponibilidad de credenciales.
4. Reservar presupuesto diario en modo demo.
5. Solicitar análisis contextual a Gemini.
6. Validar la estructura y consistencia de la respuesta.
7. Entregar recomendaciones válidas o utilizar el fallback determinista.

El presupuesto se registra en la tabla `ai_usage`, identificada por fecha UTC.

Cada intento reservado se contabiliza antes de llamar al proveedor. Los intentos fallidos también consumen presupuesto.

El contador persiste mientras se conserve la base de datos y controla intentos iniciados por la aplicación, no el consumo exacto de tokens ni la facturación del proveedor.

El fallback mantiene disponible el análisis cuando Gemini no puede utilizarse. La respuesta identifica su origen mediante el campo `source`, con valores `gemini` o `fallback`.

El análisis no modifica los productos del catálogo.

Más información en [AI_USAGE.md](docs/AI_USAGE.md).

## Testing y aseguramiento de calidad

El proyecto combina pruebas automatizadas del backend, pruebas de concurrencia en PostgreSQL y validaciones manuales del frontend.

### Resultados de validación

| Validación | Resultado |
|---|---|
| Suite automatizada actual | 123/123 PASS |
| Regresión integral definitiva local | 123/123 PASS |
| Concurrencia PostgreSQL 16 | 7/7 PASS |
| Pruebas funcionales frontend | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión React Router | 44/44 PASS |
| Total de verificaciones frontend, incluyendo regresiones | 116/116 PASS |
| Production build | PASS |
| Git whitespace check | PASS |

Los resultados de concurrencia corresponden a una ejecución anterior validada. La regresión definitiva de la suite actual se realizará antes del despliegue.

### Áreas verificadas

- Operaciones CRUD y validaciones de datos.
- Clasificación de inventario y reportes CSV.
- Protección de productos originales y capacidad del catálogo.
- Presupuesto diario de IA y persistencia.
- Validación de respuestas de Gemini y fallback.
- Rate limiting, CORS y encabezados no confiables.
- Concurrencia y rollback en PostgreSQL.
- Navegación, formularios y sincronización de estados.
- Manejo de errores y recuperación de conexión.

### Responsive testing

| Resolución | Resultado |
|---|---|
| Desktop — 1280 × 800 | 12/12 PASS |
| Tablet — 768 × 1024 | 12/12 PASS |
| Mobile — 375 × 812 | 12/12 PASS |

Las verificaciones responsive se realizaron mediante emulación de dispositivos en el navegador.

Los timeouts se comprobaron mediante una simulación controlada de fetch utilizando el módulo real del cliente HTTP.

### Validación adicional del release v1.0.0

| Área | Resultado |
|---|---|
| Regresión automatizada integral local | 123/123 PASS |
| Prueba aislada adicional QA-19/RL-05 | 1/1 PASS |
| Navegación y responsive adicional en producción | 18/18 PASS |
| CRUD temporal en producción | PASS |
| Análisis fallback en producción | 9/9 recomendaciones válidas |
| Conciliación del catálogo original | 14/14 SKUs presentes |
| Limpieza de datos temporales propios | PASS |

El smoke testing incluye restricciones justificadas sobre operaciones potencialmente destructivas y agotamiento de límites. La revisión histórica de logs y la limpieza fueron conciliadas satisfactoriamente dentro del alcance evaluado.

Los resultados corresponden a ejecuciones diferentes y no representan cobertura de código ni ausencia absoluta de defectos.

Consultar [TESTING.md](docs/TESTING.md) y [SECURITY.md](docs/SECURITY.md) para conocer el alcance de las evidencias y las limitaciones residuales.

### Ejecutar pruebas automatizadas

Desde la raíz del proyecto, con el entorno virtual activo:

```bash
python -m pytest -v --tb=short
```

Las pruebas de concurrencia requieren `TEST_POSTGRES_URL` apuntando a una base PostgreSQL de pruebas aislada.

```bash
python -m pytest tests/test_postgres_concurrency.py -v --tb=short
```

Nunca utilizar la base de datos de producción para ejecutar estas pruebas.

### Compilar el frontend

```bash
cd frontend
npm run build
```

El build ejecuta la verificación de tipos de TypeScript y el empaquetado de producción de Vite.

Más información en [TESTING.md](docs/TESTING.md).

## Instalación local

### Requisitos

- Python 3.12.
- Node.js 20 o superior, compatible con Vite y React Router 7. Entorno verificado: Node.js 24.12.0 y npm 11.6.2.
- Git.
- Docker Desktop (opcional, para pruebas PostgreSQL).
- API key de Gemini (opcional).

### 1. Clonar el repositorio

```bash
git clone https://github.com/LarryJVargas/retailflow-ai.git
cd retailflow-ai
```

### 2. Configurar el backend

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### 3. Configurar las variables de entorno

Configuración local de referencia:

```env
APP_NAME="RetailFlow AI"
APP_ENV="development"
DEBUG=True

DATABASE_URL="sqlite:///./retailflow.db"

GEMINI_API_KEY=""
GEMINI_MODEL="gemini-3.5-flash"

CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173"

RATE_LIMIT_WRITE="10/minute"
RATE_LIMIT_DELETE="5/minute"
RATE_LIMIT_AI="3/minute"

DEMO_MODE=true
DEMO_MAX_PRODUCTS=50
DEMO_AI_DAILY_LIMIT=10
```

Sin una API key válida, el sistema funciona mediante el motor determinista.

Para utilizar Gemini, configurar una clave válida y un modelo disponible para la cuenta del proveedor.

No incluir archivos `.env` ni credenciales reales en Git.

### 4. Inicializar el catálogo

```bash
python scripts/seed_data.py
```

El script incorpora los 14 productos originales de demostración de forma idempotente.

### 5. Iniciar el backend

```bash
python -m uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 6. Configurar el frontend

Abrir una segunda terminal:

```bash
cd frontend
npm ci
```

Windows:

```powershell
Copy-Item .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

Configurar `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Iniciar Vite:

```bash
npm run dev
```

Abrir http://localhost:5173.

## API REST

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/health` | Estado de la aplicación |
| GET | `/demo/status` | Estado y restricciones de la demo |
| GET | `/products` | Listado paginado de productos |
| GET | `/products/{id}` | Detalle de producto |
| POST | `/products` | Crear producto |
| PATCH | `/products/{id}` | Actualizar producto |
| DELETE | `/products/{id}` | Eliminar producto |
| GET | `/inventory/summary` | Indicadores de inventario |
| GET | `/inventory/low-stock` | Productos con bajo stock |
| GET | `/inventory/out-of-stock` | Productos agotados |
| GET | `/inventory/report` | Reporte CSV |
| POST | `/ai/analyze-inventory` | Análisis Gemini o fallback |

Los contratos completos de solicitudes, respuestas y códigos HTTP están disponibles en Swagger UI.

## Automatización de reportes

Es posible generar reportes CSV sin iniciar el frontend ni el servidor web:

```bash
python scripts/generate_report.py
```

Los reportes se almacenan en el directorio `reports/`, excluido del control de versiones.

## Despliegue

| Componente | Plataforma |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Base de datos | Supabase PostgreSQL |

### Backend — Render

Build Command:

```bash
pip install -r requirements.txt
```

Start Command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

### Frontend — Vercel

- Root Directory: `frontend`
- Build Command: `npm run build`
- Output Directory: `dist`

```env
VITE_API_BASE_URL=https://retailflow-ai-api.onrender.com
```

La configuración de rewrites de Vercel permite la navegación SPA y la recarga de rutas.

Los procedimientos completos de configuración, despliegue y operación se encuentran en [RUNBOOK.md](docs/RUNBOOK.md).

## Estructura del proyecto

```text
retailflow-ai/
├── app/
│   ├── data/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   ├── config.py
│   ├── database.py
│   ├── demo.py
│   ├── limiter.py
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── types/
│   │   └── App.tsx
│   └── vercel.json
├── scripts/
│   ├── seed_data.py
│   └── generate_report.py
├── tests/
├── docs/
│   ├── screenshots/
│   ├── ARCHITECTURE.md
│   ├── RUNBOOK.md
│   ├── TESTING.md
│   ├── AI_USAGE.md
│   └── SECURITY.md
├── .env.example
└── requirements.txt
```

## Documentación técnica

| Documento | Contenido |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Arquitectura, flujos de datos y decisiones técnicas |
| [Security](docs/SECURITY.md) | Controles de seguridad y riesgos residuales |
| [AI Usage](docs/AI_USAGE.md) | Integración de IA, validación y resiliencia |
| [Runbook](docs/RUNBOOK.md) | Instalación, despliegue, operación y troubleshooting |
| [Testing](docs/TESTING.md) | Estrategia de QA, pruebas y resultados |

## Limitaciones y roadmap

RetailFlow AI es un proyecto de demostración técnica. No pretende sustituir un sistema empresarial de gestión de inventario completo.

### Limitaciones actuales

- Catálogo y presupuesto de IA compartidos entre visitantes.
- Ausencia de autenticación y autorización por roles.
- Rate limiting en memoria y posibles límites compartidos detrás del proxy.
- Dependencia de la disponibilidad del proveedor de IA.
- Sin aislamiento individual de productos de prueba.
- Sin pronóstico predictivo de demanda ni gestión multisucursal.

### Mejoras futuras

- [ ] Autenticación y autorización RBAC.
- [ ] Aislamiento de datos por usuario o sesión.
- [ ] Rate limiting distribuido mediante Redis.
- [ ] Identificación confiable del cliente detrás de proxies.
- [ ] Migraciones de base de datos versionadas.
- [ ] Integración continua mediante GitHub Actions.
- [ ] Pruebas E2E automatizadas del frontend.
- [ ] Observabilidad y métricas operativas.
- [ ] Gestión de múltiples sucursales.
- [ ] Pronóstico de demanda y alertas automatizadas.

## Autor

**Larry Vargas**

Proyecto personal de desarrollo Full Stack, integración de inteligencia artificial y aseguramiento de calidad de software.

[GitHub](https://github.com/LarryJVargas)

## Estado de validación de v1.0.0

RetailFlow AI es una demostración pública de portfolio con datos ficticios. Los deployments de frontend y backend evaluados corresponden al commit 224e93b de la rama feat/production-deployment.

### Resultados técnicos

| Validación | Resultado |
|---|---|
| Regresión automatizada | 123/123 PASS |
| PostgreSQL | 7/7 PASS, incluidos en la regresión |
| Prueba aislada adicional QA-19/RL-05 | 1/1 PASS |
| Validaciones manuales históricas | 116/116 PASS |
| Smoke testing | 20/20 evaluados |
| Escenarios aprobados según alcance | 18 |
| Escenarios restringidos en producción | 2, aprobados localmente |
| SEC-02 histórico | 42/42 PASS |
| Cierre técnico SEC-02 | 6/6 criterios conciliados |
| Riesgos residuales | 18/18 aceptados para la demo |

La aplicación incorpora protección de productos originales, capacidad máxima de catálogo, presupuesto diario persistente de IA, rate limiting y fallback determinista.

La validación de IA en producción confirmó un fallback válido con 9/9 recomendaciones. No acredita una generación exitosa de Gemini.

### Alcance y limitaciones

La demo no ofrece autenticación individual, aislamiento de datos por visitante, alta disponibilidad garantizada ni un límite monetario garantizado de IA.

No está aprobada para gestionar inventarios comerciales reales o datos sensibles.

Los riesgos residuales fueron aceptados el 2026-12-04. La recuperación debe preservar los controles de v1.0.0; el commit anterior 633d68a no está aprobado como rollback ordinario.

El Quality Gate técnico concluyó con 40/40 criterios satisfechos o aceptados (39 aprobados y 1 condicionado). GO exclusivo para portfolio con datos ficticios; NO-GO para uso comercial real o datos sensibles. La integración en la rama principal y la publicación formal del release siguen pendientes.

Consultar:

- [Testing y Quality Gate](docs/TESTING.md)
- [Seguridad y riesgos residuales](docs/SECURITY.md)
- [Operación y recuperación](docs/RUNBOOK.md)
- [Uso y presupuesto de IA](docs/AI_USAGE.md)
