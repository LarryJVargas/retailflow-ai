
# Runbook Operativo — RetailFlow AI

**Versión:** 1.0.0
**Estado:** Smoke testing cerrado según alcance; Quality Gate técnico GO condicionado.

Este documento describe los procedimientos necesarios para instalar, configurar, ejecutar, desplegar, verificar, mantener y recuperar RetailFlow AI.

Los controles de v1.0.0 cuentan con validación local y evidencia operativa de producción dentro del alcance registrado en TESTING.md. La aprobación técnica GO condicionada fue emitida; la integración y publicación formal del release permanecen pendientes.

## 1. Infraestructura

| Componente | Tecnología / Plataforma |
|---|---|
| Frontend | React 18, TypeScript, Vite, React Router 7 |
| Backend | FastAPI, Uvicorn |
| Persistencia | SQLAlchemy |
| Base de datos local | SQLite |
| Base de datos de producción | Supabase PostgreSQL |
| Base de datos de testing | PostgreSQL 16 mediante Docker |
| Inteligencia artificial | Google Gemini API |
| Hosting frontend | Vercel |
| Hosting backend | Render |
| Control de versiones | GitHub |
| Testing | Pytest |

### URLs públicas

| Servicio | URL |
|---|---|
| Frontend | https://retailflow-ai-steel.vercel.app |
| Backend | https://retailflow-ai-api.onrender.com |
| Swagger UI | https://retailflow-ai-api.onrender.com/docs |
| Health check | https://retailflow-ai-api.onrender.com/health |
| Repositorio | https://github.com/LarryJVargas/retailflow-ai |

Estas URLs identifican los servicios públicos existentes.

La disponibilidad de las funcionalidades introducidas en v1.0.0 depende de que se haya desplegado la versión correspondiente.

## 2. Requisitos previos

- Python 3.12.
- Node.js 20 o superior y npm. Entorno verificado: Node.js 24.12.0 y npm 11.6.2.
- Git.
- Editor de código.
- Docker Desktop o Docker Engine para pruebas PostgreSQL.
- Credenciales de Gemini, opcionales.
- Acceso administrativo a Render, Vercel y Supabase para operaciones de producción.

Verificar las herramientas instaladas:

```bash
python --version
node --version
npm --version
git --version
docker --version
```

Docker no es necesario para ejecutar la aplicación con SQLite ni para realizar las pruebas funcionales ordinarias.

## 3. Instalación local

### 3.1. Clonar el repositorio

```bash
git clone https://github.com/LarryJVargas/retailflow-ai.git
cd retailflow-ai
```

Seleccionar la rama o versión que se desea ejecutar.

### 3.2. Crear el entorno virtual

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 3.3. Instalar dependencias

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Resultado esperado de la comprobación:

```text
No broken requirements found.
```

Esta comprobación verifica compatibilidad de dependencias instaladas, no ausencia de vulnerabilidades.

### 3.4. Crear el archivo de configuración

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

Ejecutar este procedimiento solamente si todavía no existe un archivo `.env`.

No sobrescribir una configuración existente sin revisarla previamente.

### 3.5. Configuración local de referencia

```env
APP_NAME="RetailFlow AI"
APP_ENV="development"
DEBUG=True

DATABASE_URL="sqlite:///./retailflow.db"

GEMINI_API_KEY=""
GEMINI_MODEL="gemini-3.5-flash"

CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"

RATE_LIMIT_WRITE="10/minute"
RATE_LIMIT_DELETE="5/minute"
RATE_LIMIT_AI="3/minute"

DEMO_MODE=false
DEMO_MAX_PRODUCTS=50
DEMO_AI_DAILY_LIMIT=10
```

La API key de Gemini es opcional.

Sin credenciales configuradas, el análisis utiliza el motor determinista.

Las variables del entorno del proceso pueden prevalecer sobre los valores del archivo `.env`.

El archivo `.env` no debe incorporarse al repositorio.

## 4. Inicialización y ejecución del backend

### 4.1. Verificar la base de datos de destino

Antes de ejecutar scripts administrativos, confirmar que la conexión corresponde al entorno esperado.

Ejemplo de comprobación local sin imprimir credenciales:

```bash
python -c "from app.config import get_settings; s=get_settings(); print('SQLite:', s.resolved_database_url.startswith('sqlite')); print('Environment:', s.app_env); print('Demo:', s.demo_mode)"
```

No ejecutar scripts de inicialización contra producción por accidente.

### 4.2. Inicializar datos

```bash
python scripts/seed_data.py
```

El script:

- Crea las tablas faltantes registradas en SQLAlchemy.
- Procesa los 14 productos definidos en `SAMPLE_PRODUCTS`.
- Comprueba la existencia de cada SKU.
- Inserta únicamente los productos inexistentes.
- Conserva los productos existentes.
- Confirma la transacción al finalizar.
- Realiza rollback ante errores de inserción.

En una base de datos inicialmente vacía, se esperan 14 productos insertados.

En una segunda ejecución sin cambios, se esperan cero inserciones y 14 productos omitidos.

La idempotencia se refiere a ejecuciones sucesivas respecto a los SKUs existentes.

El script no restaura automáticamente los valores originales de productos previamente modificados.

Tampoco aplica todas las restricciones de capacidad y protección de los endpoints públicos.

No ejecutar varias instancias del script simultáneamente.

### 4.3. Iniciar el backend

Desde la raíz del repositorio:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-proxy-headers
```

| Servicio | URL local |
|---|---|
| API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

La opción `--reload` está destinada al desarrollo local.

No debe utilizarse en el Start Command de producción.

### 4.4. Inicialización de tablas

El lifespan de FastAPI ejecuta:

```python
Base.metadata.create_all(bind=engine)
```

Este mecanismo crea las tablas faltantes registradas en los metadatos.

Las tablas requeridas por v1.0.0 son:

- `products`
- `ai_usage`

`create_all()` no constituye un sistema de migraciones versionadas.

No modifica automáticamente columnas existentes ni garantiza la compatibilidad de datos históricos con nuevos esquemas de validación.

## 5. Instalación y ejecución del frontend

Abrir una segunda terminal desde la raíz del repositorio.

```bash
cd frontend
npm ci
```

Crear `frontend/.env.local` utilizando el archivo de ejemplo como referencia.

Windows PowerShell:

```powershell
Copy-Item .env.example .env.local
```

Linux / macOS:

```bash
cp .env.example .env.local
```

No sobrescribir una configuración existente sin revisarla.

Configuración local:

```env
VITE_API_BASE_URL=http://localhost:8000
```

También puede utilizarse:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Iniciar Vite:

```bash
npm run dev
```

Acceder a:

http://localhost:5173

Verificar que el backend esté disponible.

### 5.1. Compilación de producción

Desde `frontend`:

```bash
npm run build
```

La compilación genera los archivos estáticos en `frontend/dist`.

### 5.2. Preview de la compilación

```bash
npm run preview -- --host 127.0.0.1 --port 4173
```

Acceder a:

http://127.0.0.1:4173

Para permitir las solicitudes al backend desde este origen, agregar temporalmente a la configuración CORS local:

```env
CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000,http://localhost:4173,http://127.0.0.1:4173"
```

Reiniciar el backend después de modificar la configuración.

No incorporar los orígenes locales de preview a la configuración de producción.

Las variables `VITE_` se incorporan a la compilación. Modificar la URL de la API requiere volver a compilar cuando se utiliza el bundle de producción.

## 6. Ejecución local del modo demo

### 6.1. Configuración

```env
DEMO_MODE=true
DEMO_MAX_PRODUCTS=50
DEMO_AI_DAILY_LIMIT=10
```

| Control | Valor |
|---|---|
| SKUs originales protegidos | 14 |
| Capacidad máxima | 50 productos |
| Capacidad inicial disponible | 36, si solo existen los 14 originales |
| Presupuesto de Gemini | 10 intentos diarios |
| Renovación | 00:00 UTC |

Demo Mode está desactivado por defecto.

### 6.2. Entorno aislado de validación

Para realizar pruebas manuales sin modificar la base de datos habitual, utilizar una base SQLite independiente.

Ejemplo para Windows PowerShell:

```powershell
$env:DATABASE_URL = "sqlite:///./demo_ui_test.db"
$env:APP_ENV = "development"
$env:DEBUG = "False"
$env:DEMO_MODE = "true"
$env:DEMO_MAX_PRODUCTS = "50"
$env:DEMO_AI_DAILY_LIMIT = "10"
$env:CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
```

Inicializar los datos:

```powershell
python scripts/seed_data.py
```

Iniciar el backend sin utilizar una API key real:

```powershell
python -c "import os; os.environ['GEMINI_API_KEY']=''; import uvicorn; uvicorn.run('app.main:app', host='127.0.0.1', port=8000, proxy_headers=False)"
```

La asignación explícita dentro del proceso Python evita depender del comportamiento de las variables vacías de distintas versiones de PowerShell.

Este procedimiento no requiere modificar el archivo `.env` habitual.

### 6.3. Verificar el estado

```powershell
Invoke-RestMethod http://127.0.0.1:8000/demo/status |
    ConvertTo-Json -Depth 5
```

Confirmar:

- `demo_mode` igual a true.
- Capacidad máxima igual a 50.
- Lista de 14 SKUs protegidos.
- Presupuesto diario igual a 10.
- Zona horaria de renovación UTC.

La cantidad actual de productos y el presupuesto restante dependen del estado de la base de datos utilizada.

El endpoint no confirma la disponibilidad de una API key de Gemini.

### 6.4. Desactivar temporalmente las generaciones

Para impedir nuevas reservas de Gemini mientras Demo Mode está activo:

```env
DEMO_MODE=true
DEMO_AI_DAILY_LIMIT=0
```

Reiniciar el backend para aplicar los cambios.

El fallback permanece disponible cuando el backend y los datos necesarios funcionan.

### 6.5. Finalizar las pruebas

Detener los servidores mediante Ctrl+C.

Cerrar las terminales utilizadas para el entorno aislado.

Las variables configuradas en esas sesiones no deben reutilizarse accidentalmente para otros entornos.

El archivo `demo_ui_test.db` puede conservarse para pruebas posteriores.

Eliminarlo únicamente después de confirmar que corresponde a la base descartable de testing.

## 7. Configuración de producción

### 7.1. Backend — Render

Configuración de referencia:

| Parámetro | Valor |
|---|---|
| Service type | Web Service |
| Runtime | Python |
| Region | Oregon (US West) |
| Compute plan | Free |
| Build command | pip install -r requirements.txt |
| Health check path | /health |

La disponibilidad de las opciones depende de la configuración y del plan del servicio.

### Start Command

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers
```

La opción `--no-proxy-headers` evita que Uvicorn utilice encabezados reenviados para modificar la información ASGI del cliente.

Esta configuración fue verificada mediante solicitudes controladas contra el servicio de Render.

Como consecuencia, varios visitantes pueden compartir los contadores de rate limiting asociados al proxy.

No habilitar confianza indiscriminada mediante:

```bash
--forwarded-allow-ips="*"
```

sin establecer previamente un modelo confiable de proxies.

### Variables de entorno

Configurar desde Render Dashboard > Environment.

| Variable | Valor objetivo |
|---|---|
| APP_NAME | RetailFlow AI |
| APP_ENV | production |
| DEBUG | false |
| DATABASE_URL | Conexión privada de Supabase |
| GEMINI_API_KEY | Credencial privada, opcional |
| GEMINI_MODEL | Modelo habilitado por el proveedor |
| CORS_ORIGINS | https://retailflow-ai-steel.vercel.app |
| RATE_LIMIT_WRITE | 10/minute |
| RATE_LIMIT_DELETE | 5/minute |
| RATE_LIMIT_AI | 3/minute |
| DEMO_MODE | true |
| DEMO_MAX_PRODUCTS | 50 |
| DEMO_AI_DAILY_LIMIT | 10 |

Estos valores representan la configuración objetivo de v1.0.0.

No constituyen una confirmación de que todas las variables estén actualmente aplicadas.

Verificar si guardar cambios de configuración inicia automáticamente un nuevo despliegue.

No publicar credenciales en documentación, capturas, logs o repositorios.

### 7.2. Base de datos — Supabase

La aplicación utiliza PostgreSQL mediante SQLAlchemy y psycopg2.

El archivo `.env.example` incluye un formato ilustrativo para Supabase Session Pooler:

```env
DATABASE_URL="postgresql+psycopg2://postgres.[PROJECT_REF]:[PASSWORD]@[HOST]:5432/postgres?sslmode=require"
```

Utilizar los parámetros proporcionados por el proyecto Supabase correspondiente.

No copiar literalmente los placeholders.

Confirmar:

- Proyecto de destino correcto.
- Credenciales válidas.
- Conectividad desde Render.
- Configuración SSL.
- Disponibilidad de las tablas requeridas.
- Integridad del catálogo existente.

Las tablas faltantes se crean durante la inicialización del backend.

La carga de productos originales requiere el script seed cuando dichos productos no existen.

No ejecutar el script automáticamente en cada despliegue sin evaluar sus efectos.

### 7.3. Frontend — Vercel

| Parámetro | Valor |
|---|---|
| Framework | Vite |
| Root directory | frontend |
| Build command | npm run build |
| Output directory | dist |

Variable de entorno:

```env
VITE_API_BASE_URL=https://retailflow-ai-api.onrender.com
```

Las variables con prefijo `VITE_` pueden incorporarse al bundle público.

Nunca almacenar credenciales privadas en estas variables.

### Routing SPA

El archivo `frontend/vercel.json` contiene:

```json
{
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

Esta configuración permite que las rutas de la aplicación sean resueltas por el frontend al navegar directamente o recargar la página.

### 7.4. CORS de producción

```env
CORS_ORIGINS=https://retailflow-ai-steel.vercel.app
```

Utilizar el dominio estable del frontend.

Las URLs temporales de deployments de Vercel no están necesariamente autorizadas.

El backend expone los siguientes encabezados:

```http
Retry-After
X-RateLimit-Limit
X-RateLimit-Remaining
X-RateLimit-Reset
Content-Disposition
```

Estos encabezados permiten comunicar límites de frecuencia y obtener el nombre de los reportes CSV desde el frontend.

CORS no sustituye autenticación ni autorización.

## 8. Verificaciones previas al despliegue

### 8.1. Repositorio

Desde la raíz:

```bash
git status --short
git branch --show-current
git remote -v
git diff --check
```

Revisar:

- Rama activa.
- Archivos modificados.
- Archivos nuevos.
- Exclusión de credenciales.
- Exclusión de bases de datos locales.
- Exclusión de archivos generados.
- Consistencia documental.
- Compatibilidad de dependencias.

`git diff --check` no inspecciona por sí solo el contenido de archivos todavía no incorporados al índice.

Después de preparar los archivos para commit:

```bash
git diff --cached --check
git diff --cached --stat
```

Revisar también los cambios preparados antes de confirmar el commit.

### 8.2. Validaciones automatizadas

Ejecutar la suite funcional y las pruebas PostgreSQL en un entorno aislado.

```bash
python -m pytest --collect-only -q
python -m pytest -v --tb=short
```

La suite automatizada actual contiene 123 pruebas, aprobadas en la regresión integral definitiva.

La ejecución integral definitiva local obtuvo 123/123 PASS.

Para incluir las siete pruebas específicas de PostgreSQL, configurar previamente `TEST_POSTGRES_URL` según la sección de testing de este documento.

### 8.3. Compilación frontend

```bash
cd frontend
npm ci
npm run build
```

Verificar que la compilación finalice correctamente.

### 8.4. Compatibilidad de datos existentes

Antes de desplegar los nuevos esquemas de validación, revisar los datos de producción mediante consultas de solo lectura.

```sql
SELECT COUNT(*) AS total_products
FROM products;
```

Consultar posibles valores incompatibles:

```sql
SELECT sku, name, category, price, stock, minimum_stock
FROM products
WHERE
    name IS NULL
    OR sku IS NULL
    OR category IS NULL
    OR price IS NULL
    OR stock IS NULL
    OR minimum_stock IS NULL
    OR LENGTH(name) > 100
    OR LENGTH(sku) > 50
    OR LENGTH(category) > 50
    OR price < 0
    OR price > 999999999.99
    OR price::text IN ('NaN', 'Infinity', '-Infinity')
    OR stock < 0
    OR stock > 1000000
    OR minimum_stock < 0
    OR minimum_stock > 1000000;
```

Resultado esperado:

```text
0 filas incompatibles
```

Esta consulta comprueba las restricciones indicadas, pero no sustituye la validación completa mediante los esquemas de la aplicación.

Verificar también que estén presentes los 14 SKUs originales:

```sql
SELECT sku, name, stock, minimum_stock
FROM products
WHERE sku IN (
    'ALM-ACE-001',
    'ALM-ARR-002',
    'ALM-FID-003',
    'ALM-HAR-004',
    'BEB-AGU-001',
    'BEB-GAS-002',
    'BEB-JUG-003',
    'LAC-LEC-001',
    'LAC-YOG-002',
    'LAC-QUE-003',
    'LIM-LAV-001',
    'LIM-DET-002',
    'FRE-MAN-001',
    'FRE-POL-002'
)
ORDER BY sku;
```

Comparar los resultados con `app/data/seed_products.py`.

La presencia de los SKUs no demuestra por sí sola que todos sus valores coincidan con los datos originales.

Si existen incompatibilidades, resolverlas mediante un procedimiento administrativo controlado antes de desplegar.

No realizar modificaciones masivas sin revisar los datos afectados.

## 9. Procedimiento de despliegue

### 9.1. Preparación

Antes de publicar cambios:

1. Confirmar la rama configurada en Render.
2. Confirmar la rama de producción configurada en Vercel.
3. Identificar el último despliegue estable de ambos servicios.
4. Verificar las variables de entorno.
5. Confirmar las opciones de rollback disponibles.
6. Verificar la compatibilidad de la base de datos.
7. Completar las validaciones locales.
8. Revisar si Auto-Deploy está habilitado.

Un push sobre una rama conectada a producción puede iniciar un despliegue automáticamente.

No publicar commits sin haber evaluado este comportamiento.

### 9.2. Orden recomendado

Cuando existan cambios coordinados entre backend y frontend:

1. Preparar la configuración de producción.
2. Publicar el backend actualizado mediante un despliegue controlado.
3. Verificar la inicialización de PostgreSQL.
4. Confirmar los endpoints de v1.0.0.
5. Confirmar que Demo Mode esté activo.
6. Desplegar el frontend compatible.
7. Ejecutar smoke testing.
8. Revisar los logs.

Si ambas plataformas utilizan la misma rama con despliegues automáticos, coordinar o controlar temporalmente los despliegues para evitar incompatibilidades.

### 9.3. Verificación inicial del backend

PowerShell:

```powershell
$api = "https://retailflow-ai-api.onrender.com"

Invoke-RestMethod "$api/health"

Invoke-RestMethod "$api/demo/status" |
    ConvertTo-Json -Depth 5
```

Resultados esperados para v1.0.0:

- Health check disponible.
- Entorno identificado como production.
- Demo Mode activo.
- Capacidad máxima igual a 50.
- Presupuesto diario igual a 10.
- Lista de 14 SKUs protegidos.
- Renovación del presupuesto en UTC.

Los contadores actuales pueden variar debido al uso compartido.

### 9.4. Verificar tablas

Desde el entorno administrativo de Supabase:

```sql
SELECT
    to_regclass('public.products') AS products_table,
    to_regclass('public.ai_usage') AS ai_usage_table;
```

Ambas tablas deben existir en el esquema esperado.

La tabla `ai_usage` puede estar vacía si todavía no se realizaron reservas de generación.

### 9.5. Verificar frontend

Abrir:

https://retailflow-ai-steel.vercel.app

Confirmar:

- Dashboard disponible.
- Catálogo accesible.
- Banner de Demo Mode.
- Indicadores de capacidad y presupuesto.
- Productos originales identificados como protegidos.
- Versión visible v1.0.0.
- Navegación SPA correcta.
- Ausencia de errores inesperados en consola.

## 10. Smoke testing de producción

Las siguientes verificaciones deben realizarse después de desplegar v1.0.0.

| ID | Validación | Resultado esperado |
|---|---|---|
| SM-01 | GET /health | HTTP 200 |
| SM-02 | Swagger UI | Disponible |
| SM-03 | Abrir frontend | Dashboard disponible |
| SM-04 | Consultar catálogo | Productos visibles |
| SM-05 | Consultar inventario crítico | Clasificación consistente |
| SM-06 | GET /demo/status | Configuración correcta |
| SM-07 | Crear producto de prueba | HTTP 201 |
| SM-08 | Editar producto de prueba | HTTP 200 |
| SM-09 | Eliminar producto de prueba | HTTP 204 |
| SM-10 | Verificar protección de edición | HTTP 403 en prueba controlada |
| SM-11 | Verificar protección de eliminación | HTTP 403 en prueba controlada |
| SM-12 | Intentar utilizar SKU reservado | HTTP 409 |
| SM-13 | Ejecutar análisis IA | Respuesta válida |
| SM-14 | Descargar CSV | Archivo válido |
| SM-15 | Recargar ruta SPA | Ruta conservada |
| SM-16 | Verificar diseño móvil | Interfaz utilizable |
| SM-17 | Verificar CORS | Origen autorizado |
| SM-18 | Verificar encabezados de respuesta | Encabezados correspondientes |
| SM-19 | Verificar rate limiting | Comportamiento esperado |
| SM-20 | Revisar logs y limpieza | Sin errores inesperados ni datos temporales propios |

Estos resultados representan criterios de aceptación, no resultados ya obtenidos en producción.

### 10.1. Precauciones

- Utilizar únicamente productos ficticios de prueba.
- Emplear un SKU identificable y previamente disponible.
- Confirmar la capacidad antes de crear productos.
- No modificar productos pertenecientes a otros visitantes.
- Eliminar únicamente los productos temporales creados durante la prueba.
- Evitar pruebas de carga sobre la infraestructura pública.
- No agotar deliberadamente el presupuesto de Gemini.
- No desactivar Demo Mode para realizar pruebas públicas.

Las pruebas destructivas sobre productos originales deben ejecutarse preferentemente en un entorno aislado.

Si se decide verificar directamente las restricciones en producción, confirmar primero la versión desplegada, la configuración activa y la existencia de un procedimiento de recuperación.

La prueba de eliminación de un producto original no debe ejecutarse sin una estrategia segura de recuperación.

### 10.2. Verificación de IA

Antes de ejecutar un análisis:

1. Consultar `/demo/status`.
2. Registrar el presupuesto disponible.
3. Ejecutar un análisis controlado.
4. Verificar el campo `source`.
5. Validar las cantidades sugeridas.
6. Consultar nuevamente el presupuesto.

Una respuesta fallback puede ser válida.

Si se reservó un intento antes de un fallo, el presupuesto puede disminuir aunque el resultado final sea fallback.

### 10.3. Verificación de CORS

PowerShell:

```powershell
curl.exe -i `
  -H "Origin: https://retailflow-ai-steel.vercel.app" `
  "https://retailflow-ai-api.onrender.com/demo/status"
```

Confirmar que el encabezado `Access-Control-Allow-Origin` corresponde al dominio autorizado.

Verificar también la exposición de los encabezados configurados.

La ausencia de autorización CORS para un origen distinto no impide que un cliente HTTP externo acceda directamente a una API pública.

### 10.4. Registro de ejecución de producción

**Fecha:** 2026-12-04.

- Backend: https://retailflow-ai-api.onrender.com
- Frontend: https://retailflow-ai-steel.vercel.app
- Rama de referencia: feat/production-deployment.
- Commit del frontend: 224e93b.
- Deployment de Vercel: EehzjcZ98, Ready.
- Demo Mode activo, capacidad 50 y presupuesto diario 10.
- Catálogo original: 14 SKUs protegidos.
- CRUD temporal propio: completado y limpiado.
- Análisis IA: fallback válido con 9 recomendaciones.
- CORS y límites HTTP: verificados dentro del alcance controlado.
- Conciliación final: 14/14 originales y ausencia del producto temporal propio.

No se ejecutaron operaciones potencialmente destructivas sobre productos originales ni pruebas de agotamiento deliberado de límites.

La revisión histórica de logs del 2026-12-04, 03:15:01 a 03:59:55 UTC, fue conciliada con el smoke testing. No se observaron HTTP 5xx en el extracto revisado. No implica ausencia de errores en otros intervalos.

Consultar la matriz de resultados de la sección 28 de [TESTING.md](TESTING.md).

El commit activo del backend fue identificado como 224e93b y SEC-02 quedó cerrado dentro del alcance verificado. El Quality Gate final emitió GO condicionado al alcance de portfolio.

## 11. Ejecución de pruebas automatizadas

### 11.1. Suite funcional

Desde la raíz:

```bash
python -m pytest -v --tb=short
```

Las pruebas funcionales utilizan SQLite en memoria.

Las llamadas a Gemini se simulan mediante mocks cuando corresponde.

Sin `TEST_POSTGRES_URL`, las pruebas específicas de PostgreSQL se omiten.

### 11.2. Preparar PostgreSQL aislado

Iniciar Docker Desktop o el motor Docker correspondiente.

Verificar disponibilidad:

```powershell
docker info --format '{{.ServerVersion}}'
```

Crear el contenedor descartable:

```powershell
docker run --name retailflow-postgres-test `
  -e POSTGRES_USER=retailflow_test `
  -e POSTGRES_PASSWORD=retailflow_test_local `
  -e POSTGRES_DB=retailflow_test `
  -p 127.0.0.1:5433:5432 `
  -d postgres:16
```

Las credenciales anteriores pertenecen exclusivamente a un entorno local descartable.

No reutilizarlas en producción.

El puerto se vincula a localhost.

Si el contenedor ya existe:

```powershell
docker start retailflow-postgres-test
```

Verificar disponibilidad:

```powershell
docker exec retailflow-postgres-test pg_isready -U retailflow_test -d retailflow_test
```

Resultado esperado:

```text
accepting connections
```

### 11.3. Configurar la conexión de testing

Windows PowerShell:

```powershell
$env:TEST_POSTGRES_URL = "postgresql+psycopg2://retailflow_test:retailflow_test_local@127.0.0.1:5433/retailflow_test"
```

Linux / macOS:

```bash
export TEST_POSTGRES_URL="postgresql+psycopg2://retailflow_test:retailflow_test_local@127.0.0.1:5433/retailflow_test"
```

Nunca utilizar la URL de producción para estas pruebas.

### 11.4. Ejecutar pruebas PostgreSQL

```bash
python -m pytest tests/test_postgres_concurrency.py -v --tb=short
```

Resultado obtenido en la ejecución de referencia:

```text
7 passed
```

Los escenarios verifican concurrencia del catálogo, conflictos de SKU, presupuesto de IA, persistencia y liberación de bloqueos.

### 11.5. Ejecutar regresión integral

Con PostgreSQL disponible y la variable de testing configurada:

```bash
python -m pytest --collect-only -q
python -m pytest -v --tb=short
```

Estado actual:

| Validación | Resultado |
|---|---|
| Casos recolectados | 123 |
| Pruebas PostgreSQL de referencia | 7/7 PASS |
| Regresión integral definitiva local | 123/123 PASS |

El criterio de aceptación del release es que todas las pruebas correspondientes finalicen satisfactoriamente.

No considerar aprobada una prueba únicamente porque fue recolectada.

### 11.6. Verificar limpieza

```powershell
docker exec retailflow-postgres-test psql -U retailflow_test -d retailflow_test -c "SELECT schema_name FROM information_schema.schemata WHERE schema_name LIKE 'test_%';"
```

Resultado esperado:

```text
(0 rows)
```

Este resultado fue observado durante las verificaciones anteriores.

Consultar las tablas visibles si corresponde:

```powershell
docker exec retailflow-postgres-test psql -U retailflow_test -d retailflow_test -c "\dt"
```

En una base de pruebas inicialmente vacía, no deberían permanecer tablas de pruebas fuera de los esquemas temporales utilizados.

### 11.7. Finalizar el entorno

Windows PowerShell:

```powershell
Remove-Item Env:TEST_POSTGRES_URL -ErrorAction SilentlyContinue
```

Linux / macOS:

```bash
unset TEST_POSTGRES_URL
```

Detener el contenedor:

```bash
docker stop retailflow-postgres-test
```

El contenedor puede reutilizarse posteriormente.

Para eliminarlo definitivamente:

```bash
docker rm -v retailflow-postgres-test
```

Esta última operación elimina el contenedor y sus volúmenes anónimos asociados.

Ejecutarla únicamente cuando se confirme que el entorno es descartable.

## 12. Validaciones manuales del frontend

### Resultados de referencia

| Validación | Resultado |
|---|---|
| Pruebas funcionales | 21/21 PASS |
| Verificaciones responsive | 36/36 PASS |
| Verificaciones de timeout | 2/2 PASS |
| Subtotal de verificaciones originales | 59/59 PASS |
| Regresión QA-18A | 13/13 PASS |
| Regresión React Router | 44/44 PASS |
| Total acumulado | 116/116 PASS |
| Production build | PASS |

Resoluciones utilizadas:

| Dispositivo emulado | Resolución |
|---|---|
| Desktop | 1280 × 800 |
| Tablet | 768 × 1024 |
| Mobile | 375 × 812 |

Las verificaciones responsive corresponden a emulación en navegador, no a pruebas sobre dispositivos físicos.

### Timeouts

| Operación | Timeout |
|---|---|
| Solicitudes generales del frontend | 90 segundos |
| Análisis de IA desde el frontend | 120 segundos |
| SDK Gemini | 20 segundos |

Los timeouts del frontend fueron comprobados mediante una simulación controlada de fetch utilizando el cliente HTTP real.

La simulación no constituye una prueba de latencia real del proveedor.

### Consistencia operativa

Verificar:

- Prevención de envíos duplicados.
- Bloqueo de modales durante operaciones.
- Invalidación del análisis después de cambios.
- Descarte de respuestas obsoletas.
- Manejo de HTTP 429.
- Recuperación ante errores de conexión.
- Descarga de reportes CSV.
- Navegación y recarga de rutas.

Consultar [TESTING.md](TESTING.md) para conocer los casos de prueba y las evidencias.

## 13. Monitoreo operativo

| Plataforma | Información a revisar |
|---|---|
| Render | Logs, Events, Metrics, health checks y deployments |
| Vercel | Deployments, build logs, variables y dominios |
| Supabase | Disponibilidad, conexiones, recursos e integridad |
| Google AI Studio | Cuotas, consumo, modelos y credenciales |
| GitHub | Commits, ramas y estado del repositorio |

### Verificaciones periódicas

- Disponibilidad del backend.
- Disponibilidad del frontend.
- Ocupación del catálogo.
- Presupuesto diario restante.
- Errores HTTP inesperados.
- Fallos recurrentes de Gemini.
- Estado de las credenciales.
- Cambios de infraestructura.

El presupuesto de la aplicación no reemplaza los controles de cuota y facturación del proveedor.

No existe actualmente un sistema automatizado de alertas operativas.

## 14. Diagnóstico de incidentes

### INC-01 — Backend lento o inaccesible

Posibles causas:

- Cold start de Render.
- Despliegue en curso.
- Error de inicialización.
- PostgreSQL no disponible.

Procedimiento:

1. Consultar `/health`.
2. Esperar la inicialización del servicio cuando corresponda.
3. Revisar los logs.
4. Verificar el último despliegue.
5. Revisar la conectividad con PostgreSQL.

Render Free puede suspender instancias durante períodos de inactividad.

El primer acceso posterior puede presentar demoras considerables.

### INC-02 — Error de conexión a PostgreSQL

1. Revisar el estado de Supabase.
2. Verificar la conexión configurada.
3. Confirmar credenciales y parámetros SSL.
4. Revisar logs sin divulgar secretos.
5. Reiniciar o desplegar nuevamente si corresponde.

No cambiar a SQLite como solución automática para un fallo de PostgreSQL en producción.

Esto podría generar un catálogo diferente y pérdida de persistencia esperada.

### INC-03 — Frontend sin productos

1. Consultar `/health`.
2. Consultar `/products`.
3. Revisar Network en DevTools.
4. Verificar `VITE_API_BASE_URL`.
5. Verificar `CORS_ORIGINS`.
6. Confirmar la existencia de productos.
7. Revisar posibles errores de validación de datos históricos.

### INC-04 — Error CORS

Verificar que el origen coincida exactamente con uno autorizado.

Configuración objetivo de producción:

```env
CORS_ORIGINS=https://retailflow-ai-steel.vercel.app
```

Las URLs temporales de Vercel pueden no estar autorizadas.

No utilizar un origen comodín como solución indiscriminada.

### INC-05 — Gemini no disponible

Posibles causas:

- API key ausente o inválida.
- Modelo no disponible.
- Cuota agotada.
- Timeout.
- Respuesta inválida.
- Presupuesto diario agotado.
- Error de reserva.

Procedimiento:

1. Consultar `/demo/status`.
2. Verificar el campo `source`.
3. Revisar los logs del backend.
4. Consultar el estado del proveedor.
5. Verificar el modelo configurado.

Una respuesta con `source=fallback` no constituye necesariamente un fallo.

### INC-06 — HTTP 429

La operación superó el límite de frecuencia correspondiente.

1. Consultar `Retry-After`.
2. Esperar el intervalo indicado.
3. Reintentar de forma controlada.
4. Revisar la frecuencia de solicitudes.

Los visitantes pueden compartir contadores debido a la configuración del proxy.

Los contadores de SlowAPI se almacenan en memoria y se reinician con el proceso.

No reiniciar el servicio únicamente para eludir los límites.

### INC-07 — HTTP 403 sobre productos

1. Consultar `/demo/status`.
2. Verificar si el SKU está protegido.
3. Utilizar un producto de prueba permitido.

No desactivar Demo Mode para modificar productos originales desde la interfaz pública.

### INC-08 — HTTP 409

Posibles causas:

- SKU duplicado.
- SKU reservado.
- Capacidad máxima alcanzada.
- Conflicto concurrente.

Procedimiento:

1. Revisar el detalle de la respuesta.
2. Consultar la ocupación del catálogo.
3. Utilizar un SKU disponible.
4. Eliminar únicamente productos de prueba propios cuando corresponda.

### INC-09 — HTTP 422

Revisar:

- Campos obligatorios.
- Tipos de datos.
- Longitudes máximas.
- Límites numéricos.
- Precios no finitos.
- Campos null explícitos en PATCH.

Consultar Swagger UI para verificar el contrato de la operación.

### INC-10 — HTTP 404 al recargar una ruta SPA

Verificar:

- `frontend/vercel.json`.
- Reglas de rewrite.
- Directorio de salida `dist`.
- Existencia de `index.html`.
- Deployment activo.

### INC-11 — Timeout del frontend

El cliente alcanzó el límite de espera configurado.

1. Verificar disponibilidad del backend.
2. Revisar los logs.
3. Comprobar el estado de PostgreSQL.
4. Evaluar un posible cold start.
5. Verificar la operación antes de reintentar.

Un timeout durante una escritura no demuestra que la operación haya fallado.

Antes de repetir una creación, comprobar si el SKU ya existe.

Antes de repetir una actualización o eliminación, consultar el estado actual del producto.

### INC-12 — Estado de demo inconsistente

1. Consultar directamente `/demo/status`.
2. Verificar la versión del backend.
3. Confirmar las variables activas.
4. Revisar la tabla `ai_usage`.
5. Verificar el catálogo.
6. Actualizar manualmente el frontend.

El estado público representa una observación puntual.

Otros visitantes pueden modificar los recursos compartidos entre consultas.

### INC-13 — Reporte CSV no disponible

1. Consultar `/inventory/report`.
2. Revisar el código HTTP.
3. Verificar la disponibilidad del backend.
4. Revisar CORS.
5. Confirmar la exposición de `Content-Disposition`.
6. Revisar la descarga desde el navegador.

## 15. Gestión del presupuesto de IA

### 15.1. Consultar consumo histórico

```sql
SELECT usage_date, request_count
FROM ai_usage
ORDER BY usage_date DESC
LIMIT 7;
```

### 15.2. Consultar consumo del día UTC

```sql
SELECT usage_date, request_count
FROM ai_usage
WHERE usage_date = (CURRENT_TIMESTAMP AT TIME ZONE 'UTC')::date;
```

La ausencia de un registro para el día actual puede indicar que todavía no se realizaron reservas.

El presupuesto se renueva lógicamente a las 00:00 UTC.

No requiere eliminar registros históricos ni ejecutar tareas programadas.

Los intentos reservados permanecen contabilizados aunque la generación falle.

### 15.3. Desactivación temporal

Para la versión que implementa el servicio de presupuesto:

```env
DEMO_MODE=true
DEMO_AI_DAILY_LIMIT=0
```

Aplicar mediante un reinicio o despliegue controlado.

Verificar posteriormente `/demo/status`.

El fallback permanece disponible cuando los componentes necesarios funcionan.

Esta configuración no cancela solicitudes previamente autorizadas.

No modificar manualmente el contador para eludir las restricciones.

Ante una credencial comprometida, revocarla directamente desde el proveedor.

## 16. Verificación de proxy headers

Realizar solicitudes de solo lectura.

Windows PowerShell:

```powershell
$api = "https://retailflow-ai-api.onrender.com"

curl.exe -i "$api/health?probe=baseline"

curl.exe -i `
  -H "X-Forwarded-For: 203.0.113.10" `
  "$api/health?probe=xff"

curl.exe -i `
  -H "X-Forwarded-For: 203.0.113.10, 198.51.100.20" `
  "$api/health?probe=chain"

curl.exe -i `
  -H "X-Real-IP: 192.0.2.30" `
  "$api/health?probe=real-ip"
```

Consultar Render > Logs y filtrar por:

```text
probe=
```

Las direcciones utilizadas pertenecen a rangos reservados para documentación.

### Resultado esperado

- Las solicitudes devuelven HTTP 200.
- Las direcciones artificiales no se utilizan como dirección ASGI del cliente.
- La dirección registrada corresponde a la conexión recibida por Uvicorn.

### Evidencia de referencia

Después de aplicar `--no-proxy-headers`, se obtuvieron cuatro escenarios satisfactorios.

En esa ejecución, Uvicorn registró `127.0.0.1` para las cuatro solicitudes.

Este resultado verifica el comportamiento observado de Uvicorn.

No demuestra por sí solo que el nuevo rate limiter de v1.0.0 esté correctamente desplegado.

La validación posterior incluye evidencia de límites y encabezados en producción y rechazo HTTP 429 en un entorno aislado. No se realizó agotamiento deliberado de límites en producción.

Consultar [SECURITY.md](SECURITY.md) para conocer los hallazgos y riesgos residuales.

## 17. Mantenimiento del catálogo

### 17.1. Consultar ocupación

```sql
SELECT COUNT(*) AS total_products
FROM products;
```

### 17.2. Consultar productos críticos

```sql
SELECT sku, name, stock, minimum_stock
FROM products
WHERE stock = 0 OR stock < minimum_stock
ORDER BY stock ASC;
```

### 17.3. Datos originales

La fuente de datos semilla se encuentra en:

```text
app/data/seed_products.py
```

La lista de SKUs protegidos se deriva de `SAMPLE_PRODUCTS`.

El script de inicialización es:

```bash
python scripts/seed_data.py
```

Antes de ejecutarlo:

1. Confirmar la base de datos de destino.
2. Revisar la ocupación del catálogo.
3. Identificar los SKUs faltantes.
4. Verificar los efectos de la inserción.
5. Confirmar que no se superen los límites operativos.

El script no sobrescribe productos existentes.

Las escrituras administrativas pueden quedar fuera de las restricciones del modo demo.

### 17.4. Limpieza de productos de prueba

No existe actualmente un proceso automático de limpieza.

Cuando sea necesario recuperar capacidad:

1. Identificar los productos de prueba.
2. Preservar los 14 SKUs originales.
3. Evaluar el impacto sobre otros visitantes.
4. Realizar una limpieza administrativa controlada.
5. Verificar el catálogo resultante.

No ejecutar eliminaciones masivas sin revisar previamente los registros afectados.

## 18. Generación de reportes

Endpoint:

```http
GET /inventory/report
```

El frontend permite descargar el reporte CSV.

También se dispone del script:

```bash
python scripts/generate_report.py
```

Verificar previamente la base de datos de destino.

Los reportes deben tratarse como datos operativos.

No deben contener información personal o comercial confidencial.

## 19. Recuperación y rollback

### 19.1. Fallo de despliegue del backend

1. Revisar build logs y application logs.
2. Identificar el último despliegue estable.
3. Evaluar compatibilidad con la base de datos.
4. Evaluar compatibilidad con el frontend.
5. Revisar las protecciones disponibles en la versión anterior.
6. Aplicar la estrategia de recuperación vigente de 10.9.8.E. El rollback ordinario a 633d68a queda excluido.
7. Alternativamente, desplegar un commit estable.
8. Verificar variables de entorno.
9. Ejecutar smoke testing.

Un rollback hacia una versión anterior a v1.0.0 puede desactivar:

- Protección del catálogo original.
- Límite de capacidad.
- Presupuesto persistente de IA.
- Nuevo mecanismo de identificación del cliente.
- Endpoint de estado demo.

No asumir que las variables de Demo Mode serán respetadas por una versión que no implementa esos controles.

Si el rollback elimina protecciones necesarias, evaluar restringir temporalmente el acceso público antes de restaurar el servicio.

### 19.2. Fallo de despliegue del frontend

1. Revisar los build logs.
2. Identificar el último deployment estable.
3. Restaurar o promover el deployment anterior según las opciones disponibles.
4. Verificar el dominio público.
5. Confirmar compatibilidad con el backend.
6. Ejecutar smoke testing.

### 19.3. Incidente de base de datos

1. Identificar el alcance.
2. Suspender escrituras si existe riesgo de corrupción.
3. Verificar el estado de Supabase.
4. Consultar las opciones de backup disponibles.
5. Evaluar el procedimiento de restauración.
6. Validar los datos recuperados.
7. Verificar las protecciones de la aplicación.

Un rollback de código no restaura automáticamente los datos.

Tampoco revierte cambios de esquema.

La disponibilidad de backups y mecanismos de recuperación depende del plan contratado.

No existe una garantía de recuperación automática ni un procedimiento de restauración integral previamente certificado.

## 20. Gestión de credenciales

Las credenciales deben permanecer fuera del repositorio.

Información protegida:

- `DATABASE_URL`.
- `GEMINI_API_KEY`.
- Tokens de GitHub.
- Tokens de Render.
- Tokens de Vercel.
- Deploy hooks.

Ante una posible exposición:

1. Revocar o rotar la credencial.
2. Actualizar las variables del entorno.
3. Revisar el historial de Git.
4. Revisar el consumo del proveedor.
5. Desplegar nuevamente cuando corresponda.
6. Verificar el funcionamiento del servicio.

Eliminar una credencial de un archivo no elimina automáticamente su presencia en el historial de Git.

No compartir capturas de paneles que muestren secretos.

## 21. Limitaciones operativas

- Posibles cold starts de Render Free.
- Rate limiting almacenado en memoria.
- Contadores potencialmente compartidos entre visitantes.
- Ausencia de autenticación individual.
- Ausencia de aislamiento de datos por visitante.
- Capacidad compartida del catálogo.
- Presupuesto compartido de Gemini.
- Dependencia de cuotas y disponibilidad externas.
- Ausencia de un límite monetario garantizado.
- Diferencias de concurrencia entre SQLite y PostgreSQL.
- Ausencia de migraciones versionadas.
- Ausencia de limpieza automática de productos temporales.
- Ausencia de monitoreo y alertas centralizados.
- Ausencia de garantías de alta disponibilidad.

Estas limitaciones corresponden al alcance actual de una demostración pública de portfolio.

## 22. Checklist del release v1.0.0

### Validaciones realizadas

- [x] Pruebas de concurrencia PostgreSQL de referencia.
- [x] Limpieza de esquemas temporales.
- [x] Pruebas específicas de rate limiting y CORS.
- [x] Retesting de proxy headers en Render.
- [x] Pruebas funcionales manuales del frontend.
- [x] Verificaciones responsive.
- [x] Verificaciones de timeout.
- [x] Compilación frontend de referencia.
- [x] Recolección de 123 pruebas automatizadas.

### Validaciones pendientes

- [x] Revisión final de código según alcance: inventario REL-A y preservación del commit técnico; no constituye una nueva revisión línea por línea.
- [x] Revisión final de documentación según FIN y conciliación residual REL-B.
- [x] Evidencias documentales conciliadas; capturas históricas conservadas, sin nuevas capturas.
- [x] Revisión de secretos según alcance: inspección estática y confirmación manual; no auditoría exhaustiva.
- [x] Regresión integral de las 123 pruebas: 123/123 PASS.
- [x] Compilación frontend definitiva. (Build local y deployment de Vercel satisfactorios).
- [x] Verificación de datos existentes en producción: conciliación de catálogo y PostgreSQL.
- [x] Verificación de ramas de despliegue: trazabilidad conciliada en 10.9.8.C.
- [x] Estrategia de recuperación identificada y aceptada; sin ensayo real, rollback ordinario a 633d68a excluido.
- [x] Configuración de variables de producción conciliada según alcance.
- [x] Despliegue del backend v1.0.0: commit 224e93b confirmado.
- [x] Verificación de la tabla ai_usage: SQL-01 a SQL-04; permisos y RLS conciliados en SEC-02.
- [x] Verificación de Demo Mode. (Configuración observada mediante /demo/status).
- [x] Despliegue del frontend compatible. (Commit 224e93b; deployment EehzjcZ98).
- [x] Smoke testing de producción cerrado: 20/20 evaluados; 18 aprobados según alcance y 2 restringidos.
- [x] Conciliación final de logs: intervalo histórico acreditado y SM-20 aprobado.
- [x] Limpieza de productos temporales propios. (Eliminación HTTP 204, posterior 404 y conciliación final).
- [ ] Integración de cambios en la rama principal.
- [ ] Publicación del release v1.0.0.

Actualizar este checklist únicamente después de obtener evidencia de las verificaciones correspondientes.

## 23. Documentación relacionada

- [README](../README.md)
- [Arquitectura del sistema](ARCHITECTURE.md)
- [Seguridad y riesgos residuales](SECURITY.md)
- [Integración de inteligencia artificial](AI_USAGE.md)
- [Estrategia de testing](TESTING.md)

## Consolidación operativa v1.0.0 — 10.9.8.E

Fecha de referencia: 2026-12-04.

### Trazabilidad del deployment evaluado

| Parámetro | Valor |
|---|---|
| Rama | feat/production-deployment |
| Commit técnico | 224e93b384bfd4c69626f28acc5bdbdaa59cecc9 |
| Backend activo | 224e93b |
| Backend fecha | 2026-12-02 19:28:10 ART |
| Frontend activo | 224e93b |
| Deployment Vercel | EehzjcZ98 |
| APP_ENV | production |
| DEBUG | false |
| Auto deploy backend | Off |
| Motor | PostgreSQL |
| Proveedor | Supabase |
| Conexión | Session Pooler |
| Rol configurado | postgres |
| Puerto | 5432 |
| Base de datos | postgres |
| TLS | sslmode=require |
| Data API | Deshabilitada |
| Demo Mode | Activo |
| Capacidad máxima | 50 |
| Presupuesto diario | 10 |
| Reset del presupuesto | UTC |
| SKUs originales protegidos | 14 |

Comando de inicio confirmado:

    uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-proxy-headers

La correspondencia del proyecto Supabase y Render fue confirmada por el responsable. No se registran cadenas de conexión ni credenciales.

DEBUG=false aplicado al deployment activo fue confirmado mediante historial por el responsable. El rol corresponde a la configuración de conexión, no a una consulta de una sesión activa del backend.

### Estrategia de recuperación vigente

Esta estrategia prevalece sobre cualquier recomendación histórica de restaurar automáticamente el deployment anterior.

QG-OBS-RB-01 / RR-04:

- Mecanismo de rollback de Render disponible.
- Commit anterior 633d68a identificado.
- Fecha del deployment anterior: 2026-12-01 15:19:57 ART.
- El commit anterior no contiene los controles actuales de AIUsage, reserva atómica, presupuesto persistente y protección de originales identificados durante C.2.
- Rollback ordinario a 633d68a: NOT APPROVED.
- Referencia técnica de recuperación: 224e93b.
- Riesgo residual alto, aceptado de forma condicionada el 2026-12-04.

La referencia 224e93b no constituye una segunda versión compatible ensayada ni garantiza que un redeployment resuelva un incidente.

Procedimiento para incidentes futuros:

1. Diagnosticar el incidente mediante evidencia disponible, sin exponer credenciales.
2. Evaluar contención, estado de datos, configuración y servicios externos.
3. Determinar si recuperar el commit validado puede resolver el incidente.
4. Si el propio commit contiene el defecto, preparar una corrección compatible y validarla antes de desplegar.
5. Si no existe una versión segura, priorizar la indisponibilidad temporal frente a desactivar controles obligatorios.
6. Solicitar autorización antes de cualquier recuperación efectiva.
7. Ejecutar verificaciones posteriores focalizadas según el incidente.
8. Registrar resultado, versión, configuración e integridad de datos.

### Controles obligatorios de recuperación

| ID | Control |
|---|---|
| REC-01 | Commit compatible con v1.0.0 |
| REC-02 | APP_ENV=production y DEBUG=false |
| REC-03 | Demo Mode activo y capacidad máxima 50 |
| REC-04 | Presupuesto diario persistente de 10 |
| REC-05 | Protección de los 14 SKUs originales |
| REC-06 | Permisos restringidos y RLS |
| REC-07 | Data API deshabilitada |
| REC-08 | Rate limiter y configuración de proxy compatibles |
| REC-09 | CORS y compatibilidad frontend/backend |
| REC-10 | Integridad de datos y presupuesto existente |
| REC-11 | Credenciales aisladas |
| REC-12 | Autorización antes de recuperar |

No se ha ejecutado un ensayo real de recuperación ni una restauración de backups. No se garantizan RTO o RPO. Restaurar código no restaura automáticamente configuración ni datos.

### Estado consolidado del release

- [x] Regresión automatizada 123/123.
- [x] Pruebas PostgreSQL 7/7.
- [x] QA-19/RL-05 aislado y conciliación de producción.
- [x] Compilación frontend definitiva.
- [x] Datos existentes y compatibilidad evaluada.
- [x] Backend y frontend activos identificados.
- [x] Configuración de producción conciliada.
- [x] ai_usage, permisos y RLS verificados.
- [x] SEC-02 cerrado técnicamente dentro del alcance.
- [x] Smoke testing: 20/20 evaluados.
- [x] Logs históricos revisados y limpieza propia confirmada.
- [x] Estrategia de recuperación definida y aceptada.
- [x] Aceptación explícita de los 18 riesgos.
- [x] Conciliación final del diff documental E.3: R3.2, 18/18.
- [x] Decisión definitiva E.4: GO condicionado para portfolio.
- [ ] Integración de cambios en la rama principal.
- [ ] Publicación formal del release v1.0.0.

Este registro consolida el estado de las verificaciones históricas sin afirmar que se hayan repetido.

Las capturas históricas conservan su alcance original. No se han generado nuevas capturas durante la actualización documental.

El checklist técnico no equivale a una autorización para desplegar, restaurar datos o publicar el release.

## Decisión operativa E.4

GO condicionado para portfolio. QG-17 conserva la condición RR-04; recuperación compatible no ensayada. Aplican REC-01 a REC-12 y GC-01 a GC-12. La integración en main, commit, push, tag y publicación formal requieren autorización independiente.
