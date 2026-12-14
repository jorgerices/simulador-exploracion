"""Punto de entrada principal de la API FastAPI (R7).

Expone la instancia `app` definida en `servicio.main` para que el proyecto pueda
ejecutarse indistintamente con:
    uvicorn api.main:app --reload
o:
    uvicorn servicio.main:app --reload
"""

from servicio.main import app

__all__ = ["app"]
