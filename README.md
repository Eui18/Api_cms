# CMS Core API

API principal del sistema CMS. Administra el contenido de una landing page y un blog existentes, así como sus plantillas, usuarios y operaciones de publicación.

Forma parte de una arquitectura modular de tres APIs independientes:

- **CMS Core API:** administra el contenido, las reglas de negocio y la comunicación con los otros servicios.
- **Builder API:** genera vistas previas y construye los archivos HTML para publicar los cambios.
- **Metrics API:** recibe eventos de navegación y proporciona estadísticas de la landing y el blog.

## Tecnologías

- Python 3.11+
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL
- Pydantic
- HTTPX
- python-dotenv

## Arquitectura

El proyecto utiliza una arquitectura por capas:

**Controller → Service → Repository**

| Capa | Responsabilidad |
|---|---|
| Controllers | Reciben las solicitudes HTTP y exponen los endpoints. |
| Services | Contienen las reglas de negocio y coordinan las operaciones. |
| Repositories | Gestionan el acceso y las consultas a la base de datos. |
| Models | Definen las entidades y esquemas de datos. |

Los servicios `builder_client` y `metrics_client` permiten la comunicación HTTP con las APIs externas.

## Funcionalidades

### Autenticación y usuarios
- Inicio y cierre de sesión.
- Consulta de la sesión actual.
- Administración de usuarios.
- Control de acceso por roles.

### Landing page
- Consulta de las secciones existentes.
- Creación, edición y eliminación de secciones.
- Vista previa de los cambios.
- Publicación de la landing mediante Builder API.

### Blog
- Creación y consulta de publicaciones.
- Edición y eliminación de publicaciones.
- Gestión de borradores y publicaciones.
- Filtrado por estado y categoría.
- Vista previa y publicación mediante Builder API.

### Plantillas
- Consulta de plantillas reutilizables.
- Consulta individual de plantillas.
- Creación de nuevas plantillas de secciones.

### Analíticas
- Consulta de métricas de la landing.
- Consulta de métricas del blog.
- Consulta de páginas más visitadas.
- Consulta de evolución de visitas.

## Integración entre servicios

CMS Core se comunica con Builder API mediante HTTP y autenticación con `X-API-Key`.

Builder API se encarga de generar el HTML y realizar la publicación configurada.

CMS Core también consulta Metrics API mediante HTTP y utiliza `X-API-Key` para acceder a las estadísticas administrativas.

Los tres servicios conservan sus propias responsabilidades y bases de datos.

## Estructura del proyecto

```text
Api_cms/
├── controllers/
│   ├── auth_controller.py
│   ├── landing_controller.py
│   ├── blog_controller.py
│   ├── template_controller.py
│   └── metrics_proxy_controller.py
├── models/
├── repositories/
├── services/
│   ├── auth_service.py
│   ├── landing_service.py
│   ├── blog_service.py
│   ├── template_service.py
│   ├── builder_client.py
│   └── metrics_client.py
├── config.py
├── database.py
├── dependencias.py
├── errores.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación y ejecución

### Requisitos
- Python 3.11 o superior.
- PostgreSQL.
- Bases de datos configuradas para los servicios correspondientes.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Eui18/Api_cms.git
cd Api_cms
```

### 2. Crear entorno virtual

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear el archivo `.env` a partir de `.env.example`:

```bash
copy .env.example .env
```

Configurar las variables:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contrasena@localhost:5432/cms_db

AUTH_SECRET_KEY=una_clave_secreta_larga_y_aleatoria
AUTH_TOKEN_EXPIRE_MINUTES=480

ADMIN_BOOTSTRAP_USERNAME=admin
ADMIN_BOOTSTRAP_PASSWORD=una_contrasena_segura

BUILDER_API_URL=http://localhost:8001
BUILDER_API_KEY=tu_builder_api_key
BUILDER_TIMEOUT_SECONDS=15

METRICS_API_URL=http://localhost:8002
METRICS_ADMIN_API_KEY=tu_metrics_admin_api_key
METRICS_TIMEOUT_SECONDS=5
```

Los valores deben coincidir con la configuración de las APIs correspondientes.

No subir el archivo `.env` al repositorio.

### 5. Ejecutar la API

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints principales

Todos los endpoints utilizan el prefijo `/api/v1`.

### Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/auth/login` | Iniciar sesión. |
| POST | `/auth/logout` | Cerrar sesión. |
| GET | `/auth/me` | Consultar sesión actual. |
| GET | `/auth/users` | Listar usuarios (administrador). |
| POST | `/auth/users` | Crear usuario (administrador). |

### Landing

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/landing/sections` | Consultar secciones. |
| POST | `/landing/sections` | Crear sección. |
| PATCH | `/landing/sections/{section_id}` | Editar sección. |
| DELETE | `/landing/sections/{section_id}` | Eliminar sección. |
| POST | `/landing/preview` | Generar vista previa. |
| POST | `/landing/publish` | Publicar cambios. |

### Blog

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/blog/posts` | Consultar publicaciones. |
| POST | `/blog/posts` | Crear publicación. |
| GET | `/blog/posts/{post_id}` | Consultar publicación. |
| PATCH | `/blog/posts/{post_id}` | Editar publicación. |
| DELETE | `/blog/posts/{post_id}` | Eliminar publicación. |
| POST | `/blog/preview` | Generar vista previa. |
| POST | `/blog/posts/{post_id}/publish` | Publicar una entrada. |

### Plantillas

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/templates` | Consultar plantillas. |
| GET | `/templates/{template_id}` | Consultar una plantilla. |
| POST | `/templates` | Crear plantilla. |

### Analíticas

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/projects/{project_id}/metrics` | Consultar resumen de métricas. |

Los identificadores de proyecto admitidos son `landing` y `blog`.

## Documentación

Con el servicio en ejecución:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Consideraciones

- CMS Core conserva su propia base de datos.
- Builder API y Metrics API son servicios independientes.
- Las operaciones de publicación dependen de que Builder API esté disponible y correctamente configurada.
- Las estadísticas dependen de que Metrics API esté disponible y reciba eventos reales.
- Las credenciales y claves de servicio deben mantenerse en variables de entorno.