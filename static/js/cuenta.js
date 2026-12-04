(function () {
  var raiz = document.querySelector(".cuenta");
  if (!raiz) return;
  var boton = raiz.querySelector("[aria-controls='menu-cuenta']");
  var panel = document.getElementById("menu-cuenta");
  if (!boton || !panel) return;

  function cerrar() {
    panel.hidden = true;
    boton.setAttribute("aria-expanded", "false");
  }

  function abrir() {
    panel.hidden = false;
    boton.setAttribute("aria-expanded", "true");
  }

  boton.addEventListener("click", function (evento) {
    evento.stopPropagation();
    if (panel.hidden) abrir();
    else cerrar();
  });

  document.addEventListener("click", function (evento) {
    if (!raiz.contains(evento.target)) cerrar();
  });

  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") cerrar();
  });
})();