# ─────────────────────────────────────────────────────────────
# Dockerfile – TaskManager
# Asignatura: Construcción de Software (ASUC00947)
#
# Imagen base ligera con Python 3.12.
# Se separan dependencias del código fuente para aprovechar
# la caché de capas de Docker y acelerar builds subsecuentes.
# ─────────────────────────────────────────────────────────────

FROM python:3.12-slim

# Metadatos de la imagen
LABEL maintainer="equipo-taskmanager@ucontinental.edu.pe" \
      version="1.0" \
      description="TaskManager – app web de gestión de tareas"

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# 1. Copiar solo el archivo de dependencias primero
#    → Docker reutiliza esta capa si requirements.txt no cambia
COPY requirements.txt .

# 2. Instalar dependencias sin caché local para reducir tamaño de imagen
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copiar el resto del código fuente
COPY . .

# Puerto en el que Flask escucha
EXPOSE 5000

# Variables de entorno para Flask en producción
ENV FLASK_ENV=production \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Punto de entrada: Gunicorn como servidor WSGI de producción
CMD ["python", "run.py"]
