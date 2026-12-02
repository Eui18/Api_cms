# CMS Core API

API REST del sistema **CMS (Content Management System)** para la gestión de plantillas y documentos web. Permite crear, consultar, actualizar, publicar y eliminar documentos, utilizando PostgreSQL para la persistencia de información.

Este proyecto forma parte de un ecosistema modular integrado por tres APIs independientes:

- **CMS Core API:** administra documentos, plantillas y reglas de negocio.
- **Builder API:** se encarga de generar los sitios web estáticos.
- **Metrics API:** recopila y procesa métricas de navegación.

Este repositorio contiene exclusivamente la API Core.

## Tecnologías

- **Python 3.15.0**
- **FastAPI:** desarrollo de la API REST y documentación OpenAPI.
- **Uvicorn:** servidor ASGI.
- **SQLAlchemy:** conexión y operaciones con la base de datos.
- **Pydantic:** validación de datos y esquemas.
- **PostgreSQL:** sistema de gestión de base de datos.
- **psycopg2-binary:** controlador de PostgreSQL.
- **python-dotenv:** gestión de variables de entorno.

## Funcionalidades

- Creación y consulta de plantillas.
- Creación y consulta de documentos.
- Actualización parcial de documentos.
- Publicación de documentos.
- Eliminación de documentos en estado borrador.
- Validación de datos y reglas de negocio.
- Control de acceso mediante roles de demostración.
- Paginación y filtros en los listados.
- Control de solicitudes duplicadas mediante claves de idempotencia.

## Arquitectura

El proyecto utiliza una arquitectura por capas (**Controller → Service → Repository**), separando las responsabilidades de cada componente:

| Capa | Responsabilidad |
|---|---|
| Controllers | Reciben las solicitudes HTTP y coordinan las respuestas. |
| Services | Contienen las reglas de negocio y validaciones. |
| Repositories | Gestionan las consultas y operaciones en PostgreSQL. |
| Models | Definen las entidades ORM y los esquemas de datos. |

También cuenta con módulos de configuración, seguridad, dependencias, manejo de errores y paginación.

### Estructura del proyecto

```text
Api_cms/
├── controllers/
├── models/
├── repositories/
├── services/
├── config.py
├── database.py
├── dependencias.py
├── errores.py
├── main.py
├── paginacion.py
├── seguridad.py
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación y ejecución

### Requisitos previos

- Python 3.15.0
- PostgreSQL en ejecución.
- Una base de datos creada, por ejemplo `cms_db`.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Eui18/Api_cms.git
cd Api_cms
```

### 2. Crear y activar un entorno virtual

En Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear un archivo `.env` a partir de `.env.example`:

```bash
# Windows
copy .env.example .env
```

Configurar la conexión a PostgreSQL en el archivo `.env`:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contraseña@localhost:5432/cms_db
```

Utiliza las credenciales de tu instalación local. No compartas ni subas el archivo `.env` al repositorio.

### 5. Ejecutar la API

```bash
uvicorn main:app --reload
```

Al iniciar, la aplicación crea las tablas necesarias si no existen y registra las plantillas iniciales.

## Documentación y endpoints

Con el servidor en ejecución, la documentación interactiva está disponible en:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI:** http://localhost:8000/openapi.json

Todos los endpoints utilizan el prefijo `/api/v1`.

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/templates` | Crear una plantilla. |
| GET | `/templates` | Consultar plantillas. |
| POST | `/documents` | Crear un documento. |
| GET | `/documents` | Consultar documentos. |
| GET | `/documents/{document_id}` | Obtener un documento. |
| PATCH | `/documents/{document_id}` | Actualizar un documento. |
| POST | `/documents/{document_id}/publish` | Publicar un documento. |
| DELETE | `/documents/{document_id}` | Eliminar un documento. |

## Autenticación

La API utiliza actualmente tokens fijos de demostración:

| Token | Rol |
|---|---|
| `Bearer admin123` | Administrador |
| `Bearer editor123` | Editor |

Las solicitudes protegidas requieren la cabecera `Authorization`. Para crear documentos se requieren `X-Author-Id` e `Idempotency-Key`. Para editar, publicar y eliminar documentos se requiere `X-Author-Id`.

**Nota:** esta autenticación es únicamente para demostración. No implementa JWT ni está diseñada para un entorno de producción.

## Consideraciones

- Los documentos y plantillas se almacenan en PostgreSQL.
- La idempotencia utiliza almacenamiento en memoria, por lo que sus registros se pierden al reiniciar el servidor.
- La creación de tablas se realiza mediante `SQLAlchemy` y `create_all`; actualmente no se incluyen migraciones con Alembic.
- La integración con Builder API es un marcador de posición y todavía no realiza solicitudes HTTP reales.
- Metrics API se desarrolla de forma independiente y no está integrada en este repositorio.