"""Rutas del traductor y adaptador de correos."""

from typing import Annotated

from fastapi import Depends, Query
from pydantic import Field, StringConstraints

from app.correos import Correo, adaptar
from app.limite import limitar_consultas
from app.prompt import Opciones, crear_prompt
from app.servidor import crear_app

app = crear_app("Traductor y tono de correos", "Adapta correos con un prompt CO-STAR.")

Borrador = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=10, max_length=10_000)
]


class Peticion(Opciones):
    borrador: Borrador = Field(description="Correo original o ideas sueltas")


@app.get("/api/prompt")
def ver_prompt(opciones: Annotated[Opciones, Query()]) -> dict:
    return crear_prompt(opciones).como_json()


@app.post("/api/correo", dependencies=[Depends(limitar_consultas)])
def crear_correo(peticion: Peticion) -> Correo:
    """Devuelve el correo adaptado. No guarda nada."""
    return adaptar(peticion.borrador, peticion)
