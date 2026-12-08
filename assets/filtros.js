// En móvil los filtros arrancan plegados para que el mapa se vea primero; en escritorio, abiertos.
(function () {
  var ancho = function () { return window.matchMedia('(min-width: 900px)').matches; };
  var ajustar = function (forzar) {
    var d = document.querySelector('details.filtros');
    if (!d) return false;
    if (forzar || !d.dataset.listo) { d.open = ancho(); d.dataset.listo = '1'; }
    return true;
  };
  var intentos = 0;
  var t = setInterval(function () { if (ajustar(false) || ++intentos > 40) clearInterval(t); }, 100);
  window.addEventListener('resize', function () { if (ancho()) ajustar(true); });
})();
