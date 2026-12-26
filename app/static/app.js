import { $, conEspera, conectarPrompt, copiar, crear, enviarJson, pedir } from "./comun.js";

let correo = null;

const actualizarPrompt = conectarPrompt(() => {
  const { borrador, ...opciones } = Object.fromEntries(new FormData($("formulario")));
  return pedir(`/api/prompt?${new URLSearchParams(opciones)}`);
});
$("formulario").addEventListener("change", actualizarPrompt);

function llenarLista(id, elementos) {
  $(id).replaceChildren(...elementos.map((texto) => crear("li", texto)));
  $(id).parentElement.hidden = !elementos.length;
}

function mostrar(datos) {
  correo = datos;
  $("asunto").textContent = datos.asunto;
  $("cuerpo").textContent = datos.cuerpo;
  llenarLista("cambios", datos.cambios);
  llenarLista("por-revisar", datos.por_revisar);
  // Los programas de correo esperan saltos de línea CRLF.
  const cuerpo = datos.cuerpo.replace(/\r?\n/g, "\r\n");
  $("abrir").href = `mailto:?subject=${encodeURIComponent(datos.asunto)}&body=${encodeURIComponent(cuerpo)}`;
  $("vacio").hidden = true;
  $("correo").hidden = false;
  $("resultado").scrollIntoView({ block: "nearest" });
}

$("formulario").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const datos = Object.fromEntries(new FormData(evento.target));
  conEspera($("enviar"), "Adaptando…", async () => mostrar(await enviarJson("/api/correo", datos)));
});

$("copiar").addEventListener("click", () => copiar($("copiar"), `${correo.asunto}\n\n${correo.cuerpo}`));
