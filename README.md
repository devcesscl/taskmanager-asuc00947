# TaskManager 📋

Aplicación web de gestión de tareas desarrollada como evaluación final del curso **Construcción de Software (ASUC00947)** – Universidad Continental.

## Tecnologías

| Herramienta | Propósito |
|-------------|-----------|
| Python 3.12 + Flask 3 | Backend / API REST |
| HTML5 + CSS3 + JS (Vanilla) | Frontend |
| pytest + pytest-cov | Pruebas unitarias |
| Git (main / develop) | Control de versiones |
| Docker | Contenerización |

## Estructura del proyecto

```
taskmanager/
├── app/
│   ├── __init__.py     # Fábrica de la aplicación Flask
│   ├── models.py       # Entidades Task y TaskRepository
│   └── routes.py       # Endpoints REST
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/
│   └── index.html
├── tests/
│   └── test_models.py  # 20 pruebas unitarias documentadas
├── conftest.py
├── run.py
├── requirements.txt
└── Dockerfile
```

## Instalación local

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd taskmanager

# Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Ejecutar la aplicación
python run.py
# Abrir: http://localhost:5000
```

## Ejecutar pruebas unitarias

```bash
# Correr todas las pruebas con reporte de cobertura
pytest tests/ -v --cov=app --cov-report=term-missing
```

## Docker

```bash
# Construir imagen
docker build -t taskmanager:1.0 .

# Ejecutar contenedor
docker run -p 5000:5000 taskmanager:1.0
# Abrir: http://localhost:5000
```

## Ramas Git

| Rama | Propósito |
|------|-----------|
| `main` | Código estable / producción |
| `develop` | Integración de nuevas features |

## API REST

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/tasks` | Listar todas las tareas |
| POST | `/api/tasks` | Crear nueva tarea |
| PATCH | `/api/tasks/<id>/complete` | Marcar como completada |
| DELETE | `/api/tasks/<id>` | Eliminar tarea |
| GET | `/api/stats` | Estadísticas generales |
# Rama develop activa
