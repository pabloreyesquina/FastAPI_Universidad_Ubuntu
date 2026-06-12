# FastAPI Universidad (Entorno Ubuntu/Docker)

Este proyecto es una aplicación web completa desarrollada con **FastAPI** para la gestión e interacción de datos universitarios (facultades, alumnos o profesores). Cuenta con un diseño frontend estructurado mediante plantillas HTML dinámicas (`Jinja2`), estilos CSS personalizados y lógica en JavaScript, además de estar completamente contenerizado utilizando **Docker** y **Docker Compose** para facilitar su despliegue ágil en entornos locales o servidores Ubuntu.

---

## 🛠️ Tecnologías Utilizadas

* **Backend:** [FastAPI](https://fastapi.tiangolo.com/) (Python 3) & Uvicorn como servidor ASGI.
* **Frontend:** HTML5 semántico, CSS3 personalizado (`estilo.css`) y JavaScript (ES6+) para interactividad.
* **Motor de Plantillas:** Jinja2 (integrado nativamente con FastAPI mediante `FastAPI.templating`).
* **Base de Datos / Persistencia:** Almacenamiento estructurado de datos en la carpeta local `BBDD/`.
* **Despliegue e Infraestructura:** Docker (Multi-stage build potencial) y Docker Compose para orquestación.

---

## 📁 Estructura Completa del Proyecto

El repositorio está organizado siguiendo los estándares de desarrollo web para aplicaciones Full-Stack:

```text
├── BBDD/                  # Archivos, esquemas y scripts de persistencia de la Base de Datos
├── static/                # Recursos estáticos globales (imágenes, scripts auxiliares)
├── templates/             # Plantillas HTML dinámicas procesadas por Jinja2
├── .dockerignore          # Archivos excluidos del contexto de construcción de Docker
├── .gitignore             # Archivos excluidos del control de versiones de Git
├── Dockerfile             # Configuración de construcción de la imagen Docker de la app
├── docker-compose.yml     # Orquestación de servicios y mapeo de puertos del contenedor
├── estilo.css             # Hoja de estilos generales para maquetación frontend
├── facultad.py            # Modelos de datos (Pydantic), lógica de negocio y helper funciones
├── main.py                # Punto de entrada principal del backend y definición de rutas API
├── main_facultad_2.py     # Versiones alternativas de endpoints o scripts de desarrollo
├── requirements.txt       # Listado de dependencias y librerías requeridas de Python
└── test.py                # Scripts de pruebas unitarias o de integración de las rutas