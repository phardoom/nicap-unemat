(function () {
  var root = document.getElementById("conteudo");
  var PLACEHOLDER = "NICAP_BUTTONDOWN_USERNAME";

  function checkboxes(prefix, itens, valueFn, labelFn) {
    return itens.map(function (item, i) {
      var id = prefix + "-" + i;
      var value = valueFn(item);
      var label = labelFn(item);
      return (
        '<label for="' + id + '">' +
          '<input type="checkbox" id="' + id + '" data-tag="' + NICAP.escapeHtml(value) + '"> ' +
          NICAP.escapeHtml(label) +
        "</label>"
      );
    }).join("");
  }

  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var user = (NICAP.CONFIG.BUTTONDOWN_USERNAME || "").trim();
      var form = document.getElementById("form-newsletter");
      var aviso = document.getElementById("aviso-buttondown");
      form.setAttribute("action", "https://buttondown.com/api/emails/embed-subscribe/" + encodeURIComponent(user));
      document.getElementById("tags-segmentos").innerHTML = checkboxes(
        "seg",
        dados.metadados.segmentos,
        function (s) { return NICAP.tagSegmento(s.nome); },
        function (s) { return s.nome; }
      );
      document.getElementById("tags-campus").innerHTML = checkboxes(
        "cam",
        dados.metadados.campus,
        function (c) { return NICAP.tagCampus(c.nome); },
        function (c) { return c.nome; }
      );

      var botao = form.querySelector('button[type="submit"]');
      if (!user || user === PLACEHOLDER) {
        aviso.hidden = false;
        if (botao) {
          botao.disabled = true;
          botao.setAttribute("aria-describedby", "aviso-buttondown");
        }
        form.addEventListener("submit", function (ev) {
          ev.preventDefault();
          aviso.hidden = false;
          aviso.focus();
        });
      } else {
        aviso.hidden = true;
        form.addEventListener("submit", function () {
          form.querySelectorAll('input[name="tag"][data-dynamic="1"]').forEach(function (n) { n.remove(); });
          form.querySelectorAll("input[type=checkbox][data-tag]:checked").forEach(function (box) {
            var hidden = document.createElement("input");
            hidden.type = "hidden";
            hidden.name = "tag";
            hidden.value = box.getAttribute("data-tag");
            hidden.setAttribute("data-dynamic", "1");
            form.appendChild(hidden);
          });
        });
      }
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
