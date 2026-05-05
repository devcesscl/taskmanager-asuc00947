# conftest.py – configuración global de pytest
import sys
import os

# Asegurar que el directorio raíz esté en el path para importar app.*
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
