# CMS Core API

API principal del sistema CMS. Administra el contenido de la landing page y del blog, así como sus plantillas, usuarios, autenticación y operaciones administrativas.

Forma parte de una arquitectura modular compuesta por tres APIs independientes:

- **CMS Core API:** administra el contenido, las reglas de negocio, los usuarios y la comunicación con los servicios externos.
- **Builder API:** genera vistas previas y construye los archivos HTML para publicar los cambios de la landing page.
- **Metrics API:** recibe eventos de navegación y proporciona estadísticas de la landing y el blog.

Cada servicio conserva responsabilidades independientes para facilitar el mantenimiento, la integración y la evolución del sistema.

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
| Controllers | Reciben las solicitudes HTTP, validan las entradas mediante los esquemas correspondientes y exponen los endpoints. |
| Services | Contienen las reglas de negocio y coordinan las operaciones del sistema. |
| Repositories | Gestionan el acceso y las consultas a la base de datos. |
| Models | Definen las entidades y los esquemas de datos utilizados por la aplicación. |

Los servicios `builder_client` y `metrics_client` permiten la comunicación HTTP con las APIs externas.

Esta separación permite mantener las reglas de negocio independientes de los controladores y del acceso directo a los datos.

## Funcionalidades

### Autenticación y usuarios

- Inicio y cierre de sesión.
- Consulta de la sesión actual.
- Administración de usuarios.
- Control de acceso mediante roles.
- Protección de endpoints administrativos.
- Configuración de credenciales y duración de sesión mediante variables de entorno.

### Landing page

- Consulta de las secciones existentes.
- Creación de nuevas secciones.
- Edición de secciones.
- Eliminación de secciones.
- Generación de vistas previas.
- Publicación de los cambios mediante Builder API.

CMS Core administra el contenido de la landing y coordina con Builder API la generación y publicación del resultado.

### Blog

- Creación de publicaciones.
- Consulta de publicaciones.
- Edición de artículos existentes.
- Eliminación de borradores.
- Gestión de estados de publicación.
- Filtrado por estado y categoría.
- Generación de vistas previas de los artículos.
- Publicación de artículos mediante la actualización de su estado en la base de datos de CMS Core.
- Consulta pública de artículos publicados mediante endpoints de solo lectura.
- Consulta individual de artículos mediante su slug.

La administración editorial del blog pertenece a CMS Core. La publicación de un artículo consiste en actualizar su estado a `PUBLICADO` y registrar su fecha de publicación.

La generación y publicación de la landing mediante Builder API es independiente de la publicación editorial del blog.

### Plantillas

- Consulta de plantillas reutilizables.
- Consulta individual de plantillas.
- Creación de nuevas plantillas de secciones.

Las plantillas permiten reutilizar estructuras de contenido dentro de la landing page.

### Analíticas

- Consulta de métricas de la landing.
- Consulta de métricas del blog.
- Consulta de páginas más visitadas.
- Consulta de evolución de visitas.
- Comunicación con Metrics API para obtener estadísticas administrativas.

## Integración entre servicios

### CMS Core API y Builder API

CMS Core se comunica con Builder API mediante solicitudes HTTP y autenticación con `X-API-Key`.

Builder API se encarga exclusivamente de:

- Generar vistas previas de la landing.
- Construir el HTML correspondiente a la landing.
- Publicar los cambios mediante el mecanismo de despliegue configurado.

La administración y publicación editorial del blog no dependen de Builder API.

### CMS Core API y Blog-Vio

CMS Core conserva los artículos del blog en su propia base de datos.

Blog-Vio consume los artículos publicados mediante los endpoints públicos de CMS Core:

- `GET /api/v1/public/blog/posts`
- `GET /api/v1/public/blog/posts/{slug}`

Estos endpoints son de solo lectura y únicamente permiten consultar artículos cuyo estado sea `PUBLICADO`.

Los borradores permanecen disponibles exclusivamente para la administración del CMS.

### CMS Core API y Metrics API

CMS Core consulta Metrics API mediante HTTP y utiliza `X-API-Key` para acceder a las estadísticas administrativas.

Metrics API mantiene su propia responsabilidad de recibir y procesar los eventos de navegación generados por los sitios web.

### Separación de responsabilidades

| Servicio | Responsabilidad principal |
|---|---|
| CMS Core API | Administración de contenido, usuarios, autenticación y publicación editorial del blog. |
| Builder API | Generación y publicación de la landing page. |
| Metrics API | Recepción, procesamiento y consulta de métricas. |
| Frontend CMS | Interfaz administrativa para gestionar el contenido. |
| Landing-Vio | Sitio público de la landing page. |
| Blog-Vio | Sitio público que consume los artículos publicados. |

## Estructura del proyecto

```text
Api_cms/
├── controllers/
│   ├── auth_controller.py
│   ├── landing_controller.py
│   ├── blog_controller.py
│   ├── public_blog_controller.py
│   ├── template_controller.py
│   └── metrics_proxy_controller.py
├── models/
│   ├── blog_post.py
│   └── schemas.py
├── repositories/
│   ├── auth_repository.py
│   ├── blog_repository.py
│   ├── landing_repository.py
│   └── ...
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
- Una base de datos configurada para CMS Core.
- Acceso a Builder API para las operaciones de la landing.
- Acceso a Metrics API para las consultas administrativas de analíticas.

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

Windows:

```powershell
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Configurar las variables de entorno:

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

Los valores deben coincidir con la configuración de los servicios correspondientes.

**Importante:** las variables de Builder API se utilizan para las operaciones de generación y publicación de la landing. La publicación editorial del blog se realiza directamente en CMS Core y no requiere conexión con Builder API.

No subir el archivo `.env` al repositorio.

### 5. Ejecutar la API

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

La API estará disponible en:

```text
http://localhost:8000
```

## Endpoints principales

Todos los endpoints utilizan el prefijo `/api/v1`.

### Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/auth/login` | Iniciar sesión. |
| POST | `/auth/logout` | Cerrar sesión. |
| GET | `/auth/me` | Consultar sesión actual. |
| GET | `/auth/users` | Listar usuarios. |
| POST | `/auth/users` | Crear usuario. |

### Landing

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/landing/sections` | Consultar secciones. |
| POST | `/landing/sections` | Crear sección. |
| PATCH | `/landing/sections/{section_id}` | Editar sección. |
| DELETE | `/landing/sections/{section_id}` | Eliminar sección. |
| POST | `/landing/preview` | Generar vista previa de la landing. |
| POST | `/landing/publish` | Publicar cambios mediante Builder API. |

### Blog administrativo

Estos endpoints requieren autenticación y los permisos correspondientes.

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/blog/posts` | Consultar publicaciones. |
| POST | `/blog/posts` | Crear una publicación en borrador. |
| GET | `/blog/posts/{post_id}` | Consultar una publicación por ID. |
| PATCH | `/blog/posts/{post_id}` | Editar una publicación. |
| DELETE | `/blog/posts/{post_id}` | Eliminar un borrador. |
| POST | `/blog/preview` | Generar vista previa de las publicaciones. |
| POST | `/blog/posts/{post_id}/publish` | Publicar una entrada en CMS Core. |

### Blog público

Estos endpoints son de solo lectura y no requieren autenticación administrativa.

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/public/blog/posts` | Consultar artículos publicados. |
| GET | `/public/blog/posts/{slug}` | Consultar un artículo publicado mediante su slug. |

Los endpoints públicos únicamente devuelven publicaciones con estado `PUBLICADO`.

### Plantillas

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/templates` | Consultar plantillas. |
| GET | `/templates/{template_id}` | Consultar una plantilla. |
| POST | `/templates` | Crear una plantilla. |

### Analíticas

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/projects/{project_id}/metrics` | Consultar resumen de métricas de un proyecto. |

Los identificadores de proyecto admitidos son `landing` y `blog`.

## Documentación interactiva

Con el servicio en ejecución:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI JSON:** http://localhost:8000/openapi.json

## Consideraciones

- CMS Core conserva su propia base de datos y administra el contenido editorial.
- Los artículos del blog se crean y editan como borradores hasta que son publicados.
- La publicación del blog se realiza mediante CMS Core, actualizando el estado y la fecha de publicación del artículo.
- Blog-Vio consume únicamente artículos publicados mediante los endpoints públicos.
- Builder API se encarga exclusivamente de generar y publicar la landing page.
- Metrics API es un servicio independiente que recibe y proporciona información de analíticas.
- Las estadísticas dependen de que Metrics API esté disponible y reciba eventos reales.
- Las claves de autenticación y credenciales deben mantenerse en variables de entorno.
- El archivo `.env` no debe incluirse en el repositorio.
