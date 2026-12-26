"""Traduce el correo y adapta su tono."""

from pydantic import BaseModel

from app import cliente_ia, config
from app.prompt import Opciones, crear_prompt


class Correo(BaseModel):
    asunto: str
    cuerpo: str
    cambios: list[str]
    por_revisar: list[str]


def adaptar(borrador: str, opciones: Opciones) -> Correo:
    if config.MODO_DEMO:
        return _adaptar_demo(borrador, opciones)
    prompt = crear_prompt(opciones)
    return cliente_ia.generar(prompt.texto(), f"<correo>\n{borrador}\n</correo>", Correo)


# Saludo y despedida de ejemplo. Muestran el resultado sin llamar a la IA.
DEMO = {
    "formal": ("Estimado/a [nombre]:", "Atentamente,"),
    "cordial": ("Hola, [nombre]:", "Un saludo cordial,"),
    "directo": ("Hola, [nombre]:", "Gracias,"),
    "persuasivo": ("Hola, [nombre]:", "Quedo a la espera de tu respuesta,"),
    "conciliador": ("Hola, [nombre]:", "Gracias por tu comprensión,"),
}


def _adaptar_demo(borrador: str, opciones: Opciones) -> Correo:
    saludo, despedida = DEMO[opciones.tono]
    return Correo(
        asunto="Asunto de demostración",
        cuerpo=f"{saludo}\n\n{borrador}\n\n{despedida}\n[tu nombre]",
        cambios=[f"Se agregó un saludo y una despedida de tono {opciones.tono}."],
        por_revisar=["En modo demo el texto no se traduce ni se reescribe."],
    )
