(function () {
  var MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
  ];

  function iso(fecha) {
    var mes = String(fecha.getMonth() + 1).padStart(2, "0");
    var dia = String(fecha.getDate()).padStart(2, "0");
    return fecha.getFullYear() + "-" + mes + "-" + dia;
  }

  function parseIso(valor) {
    var partes = /^(\d{4})-(\d{2})-(\d{2})$/.exec(valor || "");
    if (!partes) return null;
    var fecha = new Date(Number(partes[1]), Number(partes[2]) - 1, Number(partes[3]));
    if (fecha.getFullYear() !== Number(partes[1])) return null;
    return fecha;
  }

  function visible(fecha) {
    if (!fecha) return "dd-mm-aaaa";
    var dia = String(fecha.getDate()).padStart(2, "0");
    var mes = String(fecha.getMonth() + 1).padStart(2, "0");
    return dia + "-" + mes + "-" + fecha.getFullYear();
  }

  function icono(nombre) {
    var nodo = document.createElement("span");
    nodo.className = "material-symbols-outlined";
    nodo.setAttribute("aria-hidden", "true");
    nodo.textContent = nombre;
    return nodo;
  }

  var paneles = [];

  function cerrarOtros(actual) {
    paneles.forEach(function (cerrar) {
      if (cerrar !== actual) cerrar();
    });
  }

  document.addEventListener("click", function (evento) {
    if (!evento.target.closest("[data-estado], [data-fecha], [data-suggest]")) {
      cerrarOtros(null);
    }
  });

  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") cerrarOtros(null);
  });

  document.querySelectorAll("[data-estado]").forEach(function (raiz) {
    var select = raiz.querySelector("select");
    var boton = raiz.querySelector(".picker__trigger");
    var valor = raiz.querySelector(".picker__value");
    var panel = raiz.querySelector(".picker__panel");
    if (!select || !boton || !panel) return;

    function etiqueta() {
      var opcion = select.options[select.selectedIndex];
      valor.textContent = opcion ? opcion.textContent : "Todos";
    }

    function cerrar() {
      panel.hidden = true;
      boton.setAttribute("aria-expanded", "false");
    }

    function abrir() {
      cerrarOtros(cerrar);
      panel.replaceChildren();
      Array.prototype.forEach.call(select.options, function (opcion) {
        var item = document.createElement("li");
        item.setAttribute("role", "option");
        item.setAttribute("aria-selected", opcion.selected ? "true" : "false");
        item.tabIndex = -1;
        item.textContent = opcion.textContent;
        item.addEventListener("click", function (evento) {
          evento.stopPropagation();
          select.value = opcion.value;
          etiqueta();
          cerrar();
        });
        panel.appendChild(item);
      });
      panel.hidden = false;
      boton.setAttribute("aria-expanded", "true");
    }

    boton.addEventListener("click", function (evento) {
      evento.stopPropagation();
      if (panel.hidden) abrir();
      else cerrar();
    });
    etiqueta();
    paneles.push(cerrar);
  });

  document.querySelectorAll("[data-fecha]").forEach(function (raiz) {
    var entrada = raiz.querySelector("input");
    var boton = raiz.querySelector(".picker__trigger");
    var valor = raiz.querySelector(".picker__value");
    var panel = raiz.querySelector(".cal");
    if (!entrada || !boton || !panel) return;
    var cursor = parseIso(entrada.value) || new Date();

    function pintarEtiqueta() {
      valor.textContent = visible(parseIso(entrada.value));
      valor.classList.toggle("picker__value--vacio", !entrada.value);
    }

    function cerrar() {
      panel.hidden = true;
      boton.setAttribute("aria-expanded", "false");
    }

    function elegir(fecha) {
      entrada.value = iso(fecha);
      cursor = fecha;
      pintarEtiqueta();
      cerrar();
    }

    function pintar() {
      panel.replaceChildren();
      var vista = new Date(cursor.getFullYear(), cursor.getMonth(), 1);
      var barra = document.createElement("div");
      barra.className = "cal__bar";
      var prev = document.createElement("button");
      prev.type = "button";
      prev.className = "cal__nav";
      prev.setAttribute("aria-label", "Mes anterior");
      prev.appendChild(icono("chevron_left"));
      prev.addEventListener("click", function (evento) {
        evento.stopPropagation();
        cursor = new Date(cursor.getFullYear(), cursor.getMonth() - 1, 1);
        pintar();
      });
      var titulo = document.createElement("span");
      titulo.className = "cal__titulo";
      titulo.textContent = MESES[vista.getMonth()] + " " + vista.getFullYear();
      var next = document.createElement("button");
      next.type = "button";
      next.className = "cal__nav";
      next.setAttribute("aria-label", "Mes siguiente");
      next.appendChild(icono("chevron_right"));
      next.addEventListener("click", function (evento) {
        evento.stopPropagation();
        cursor = new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1);
        pintar();
      });
      barra.append(prev, titulo, next);

      var semana = document.createElement("div");
      semana.className = "cal__semana";
      ["lu", "ma", "mi", "ju", "vi", "sá", "do"].forEach(function (dia) {
        var celda = document.createElement("span");
        celda.textContent = dia;
        semana.appendChild(celda);
      });

      var grilla = document.createElement("div");
      grilla.className = "cal__grilla";
      var inicio = (vista.getDay() + 6) % 7;
      var dias = new Date(vista.getFullYear(), vista.getMonth() + 1, 0).getDate();
      var elegida = parseIso(entrada.value);
      var i;
      for (i = 0; i < inicio; i += 1) {
        var vacio = document.createElement("span");
        grilla.appendChild(vacio);
      }
      for (i = 1; i <= dias; i += 1) {
        var diaBtn = document.createElement("button");
        diaBtn.type = "button";
        diaBtn.className = "cal__dia";
        diaBtn.textContent = String(i);
        var fechaDia = new Date(vista.getFullYear(), vista.getMonth(), i);
        if (elegida && iso(elegida) === iso(fechaDia)) diaBtn.classList.add("is-selected");
        diaBtn.addEventListener("click", function (fecha) {
          return function (evento) {
            evento.stopPropagation();
            elegir(fecha);
          };
        }(fechaDia));
        grilla.appendChild(diaBtn);
      }

      var acciones = document.createElement("div");
      acciones.className = "cal__acciones";
      var borrar = document.createElement("button");
      borrar.type = "button";
      borrar.className = "cal__link";
      borrar.textContent = "Borrar";
      borrar.addEventListener("click", function (evento) {
        evento.stopPropagation();
        entrada.value = "";
        pintarEtiqueta();
        cerrar();
      });
      var hoy = document.createElement("button");
      hoy.type = "button";
      hoy.className = "cal__link";
      hoy.textContent = "Hoy";
      hoy.addEventListener("click", function (evento) {
        evento.stopPropagation();
        elegir(new Date());
      });
      acciones.append(borrar, hoy);
      panel.append(barra, semana, grilla, acciones);
    }

    function abrir() {
      cerrarOtros(cerrar);
      cursor = parseIso(entrada.value) || new Date();
      pintar();
      panel.hidden = false;
      boton.setAttribute("aria-expanded", "true");
    }

    boton.addEventListener("click", function (evento) {
      evento.stopPropagation();
      if (panel.hidden) abrir();
      else cerrar();
    });
    boton.addEventListener("keydown", function (evento) {
      if (panel.hidden) return;
      var delta = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[evento.key];
      if (!delta) return;
      evento.preventDefault();
      cursor = new Date(cursor.getFullYear(), cursor.getMonth(), cursor.getDate() + delta);
      elegir(cursor);
      abrir();
    });
    pintarEtiqueta();
    paneles.push(cerrar);
  });

  document.querySelectorAll("[data-suggest]").forEach(function (raiz) {
    var entrada = raiz.querySelector("input");
    var panel = raiz.querySelector(".suggest__panel");
    var url = raiz.getAttribute("data-suggest-url");
    if (!entrada || !panel || !url) return;
    var espera = null;
    var items = [];
    var activo = -1;

    function cerrar() {
      panel.hidden = true;
      panel.replaceChildren();
      activo = -1;
    }

    function ir(indice) {
      var item = items[indice];
      if (!item) return;
      window.location.href = "/solicitudes/" + item.pk + "/";
    }

    function pintar() {
      panel.replaceChildren();
      if (!items.length) {
        var vacio = document.createElement("li");
        vacio.className = "suggest__empty";
        vacio.textContent = "Sin coincidencias";
        panel.appendChild(vacio);
      } else {
        items.forEach(function (item, indice) {
          var fila = document.createElement("li");
          fila.setAttribute("role", "option");
          fila.setAttribute("aria-selected", indice === activo ? "true" : "false");
          fila.className = "suggest__item";
          var titulo = document.createElement("span");
          titulo.className = "suggest__titulo";
          titulo.textContent = item.titulo;
          var fecha = document.createElement("span");
          fecha.className = "suggest__fecha";
          fecha.textContent = item.fecha;
          var badge = document.createElement("span");
          var cerrada = item.estado === "cerrada";
          badge.className = "badge " + (cerrada ? "badge--cerrada" : "badge--abierta");
          badge.appendChild(icono(cerrada ? "check_circle" : "pending"));
          badge.appendChild(document.createTextNode(cerrada ? "Cerrada" : "Abierta"));
          fila.append(icono("description"), titulo, fecha, badge);
          fila.addEventListener("mousedown", function (evento) {
            evento.preventDefault();
            ir(indice);
          });
          panel.appendChild(fila);
        });
      }
      panel.hidden = false;
    }

    entrada.setAttribute("aria-autocomplete", "list");
    entrada.setAttribute("aria-expanded", "false");
    entrada.addEventListener("input", function () {
      window.clearTimeout(espera);
      var q = entrada.value.trim();
      if (!q) {
        cerrar();
        entrada.setAttribute("aria-expanded", "false");
        return;
      }
      espera = window.setTimeout(function () {
        fetch(url + "?q=" + encodeURIComponent(q), { headers: { Accept: "application/json" } })
          .then(function (respuesta) { return respuesta.ok ? respuesta.json() : []; })
          .then(function (datos) {
            items = Array.isArray(datos) ? datos : [];
            activo = -1;
            pintar();
            entrada.setAttribute("aria-expanded", "true");
          })
          .catch(cerrar);
      }, 250);
    });
    entrada.addEventListener("keydown", function (evento) {
      if (panel.hidden) return;
      if (evento.key === "ArrowDown" || evento.key === "ArrowUp") {
        evento.preventDefault();
        if (!items.length) return;
        activo = evento.key === "ArrowDown"
          ? Math.min(items.length - 1, activo + 1)
          : Math.max(0, activo - 1);
        pintar();
      } else if (evento.key === "Enter" && activo >= 0) {
        evento.preventDefault();
        ir(activo);
      } else if (evento.key === "Escape") {
        cerrar();
        entrada.setAttribute("aria-expanded", "false");
      }
    });
    paneles.push(cerrar);
  });
})();
