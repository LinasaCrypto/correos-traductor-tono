import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.prompt import AUDIENCIAS, IDIOMAS, TONOS, Opciones, crear_prompt

cliente = TestClient(app)

BORRADOR = "No llego a la reunión del martes, ¿la pasamos al jueves a las 10?"
CORREO = {
    "asunto": "Rescheduling Tuesday's meeting", "cuerpo": "Hi [name],\nCould we meet Thursday?",
    "cambios": ["Se pidió el cambio al inicio."], "por_revisar": [],
}


def adaptar(**datos):
    return cliente.post("/api/correo", json={"borrador": BORRADOR, **datos})


def test_demo_conserva_el_borrador():
    datos = adaptar(tono="formal").json()
    assert BORRADOR in datos["cuerpo"]
    assert datos["cuerpo"].startswith("Estimado")


def test_envia_el_prompt_costar(ia_simulada):
    recibidas = ia_simulada(CORREO)
    datos = adaptar(idioma="ingles", tono="directo", audiencia="jefatura", objetivo="Mover la cita")
    assert datos.json() == CORREO
    sistema = recibidas[0]["system"]
    for parte in ("Contexto", "Objetivo", "Estilo", "Tono", "Audiencia", "Respuesta"):
        assert f"# {parte}\n" in sistema
    for esperado in ("inglés", TONOS["directo"], AUDIENCIAS["jefatura"], "Mover la cita"):
        assert esperado in sistema
    assert BORRADOR in recibidas[0]["messages"][0]["content"]


@pytest.mark.parametrize("campo,valores", [
    ("idioma", IDIOMAS), ("tono", TONOS), ("audiencia", AUDIENCIAS)
])
def test_cada_opcion_cambia_el_prompt(campo, valores):
    textos = {crear_prompt(Opciones(**{campo: valor})).texto() for valor in valores}
    assert len(textos) == len(valores)


def test_ver_prompt():
    assert cliente.get("/api/prompt?tono=formal").json()["marco"] == "CO-STAR"


def test_valida_los_datos():
    assert adaptar(borrador="   hola   ").status_code == 422
    assert adaptar(borrador="x" * 10_001).status_code == 422
    assert adaptar(tono="sarcástico").status_code == 422


def test_fallo_de_la_ia(ia_simulada):
    ia_simulada("", 500)
    assert adaptar().status_code == 502
