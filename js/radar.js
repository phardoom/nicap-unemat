(function () {
  var root = document.getElementById("conteudo");

  function options(lista, valueFn, labelFn) {
    return lista.map(function (item) {
      return '<option value="' + NICAP.escapeHtml(valueFn(item)) + '">' + NICAP.escapeHtml(labelFn(item)) + "</option>";
    }).join("");
  }

  function lerFiltros() {
    return {
      busca: document.getElementById("q").value,
      segmento: document.getElementById("filtro-segmento").value,
      campus: document.getElementById("filtro-campus").value,
      grupo: document.getElementById("filtro-grupo").value,
      bloco: document.getElementById("filtro-bloco").value,
      prazo: document.getElementById("filtro-prazo").value,
      status: document.getElementById("filtro-status").value,
    };
  }

  function render(dados) {
    var agora = new Date();
    var filtradas = NICAP.ordenarPorPrazo(NICAP.filtrar(dados.oportunidades, lerFiltros(), agora), agora);
    var meta = document.getElementById("resultado-meta");
    meta.textContent = filtradas.length + " oportunidade(s) encontrada(s) · prazos classificados em " + agora.toLocaleString("pt-BR");
    document.getElementById("lista").innerHTML = filtradas.map(function (op) {
      return NICAP.cartaoOportunidade(op, agora);
    }).join("") || '<p class="aviso aviso-info">Nenhuma oportunidade com esses filtros.</p>';

    var hash = decodeURIComponent((location.hash || "").replace(/^#/, ""));
    if (hash) {
      var alvo = document.getElementById(hash);
      if (alvo) alvo.scrollIntoView({ block: "start" });
    }
  }

  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var meta = dados.metadados;
      document.getElementById("filtro-segmento").innerHTML =
        '<option value="">Todos os segmentos</option>' +
        options(meta.segmentos, function (s) { return String(s.numero); }, function (s) { return s.numero + " · " + s.nome; });
      document.getElementById("filtro-campus").innerHTML =
        '<option value="">Todos os câmpus</option>' +
        options(meta.campus, function (c) { return c.nome; }, function (c) { return c.nome; });
      document.getElementById("filtro-grupo").innerHTML =
        '<option value="">Todos os grupos</option>' +
        options(meta.grupos_fonte, function (g) { return g.nome; }, function (g) { return g.nome; });
      document.getElementById("filtro-bloco").innerHTML =
        '<option value="">Todos os blocos</option>' +
        options(NICAP.blocosTematicos(meta), function (b) { return b.bloco; }, function (b) { return b.bloco + " · " + b.nome; });

      var params = new URLSearchParams(location.search);
      ["segmento", "campus", "grupo", "bloco", "prazo", "status", "q"].forEach(function (chave) {
        var mapa = {
          segmento: "filtro-segmento",
          campus: "filtro-campus",
          grupo: "filtro-grupo",
          bloco: "filtro-bloco",
          prazo: "filtro-prazo",
          status: "filtro-status",
          q: "q",
        };
        if (params.get(chave)) document.getElementById(mapa[chave]).value = params.get(chave);
      });

      ["q", "filtro-segmento", "filtro-campus", "filtro-grupo", "filtro-bloco", "filtro-prazo", "filtro-status"].forEach(function (id) {
        document.getElementById(id).addEventListener("input", function () { render(dados); });
        document.getElementById(id).addEventListener("change", function () { render(dados); });
      });
      document.getElementById("limpar").addEventListener("click", function () {
        document.getElementById("q").value = "";
        document.getElementById("filtro-segmento").value = "";
        document.getElementById("filtro-campus").value = "";
        document.getElementById("filtro-grupo").value = "";
        document.getElementById("filtro-bloco").value = "";
        document.getElementById("filtro-prazo").value = "";
        document.getElementById("filtro-status").value = "";
        render(dados);
      });

      var descartes = (dados.descartadas || []).map(function (op) {
        return (
          '<article class="descarte">' +
            "<h3>" + NICAP.escapeHtml(op.titulo) + "</h3>" +
            "<p>" + NICAP.escapeHtml(op.orgao || "") + "</p>" +
            '<p class="motivo"><strong>Motivo do descarte:</strong> ' + NICAP.escapeHtml(op.motivo_descarte || "") + "</p>" +
            (op.link_oficial
              ? '<p><a href="' + NICAP.escapeHtml(op.link_oficial) + '" rel="noopener noreferrer" target="_blank">Fonte oficial</a></p>'
              : "") +
          "</article>"
        );
      }).join("");
      document.getElementById("descartes").innerHTML = descartes;
      document.getElementById("count-descartes").textContent = String((dados.descartadas || []).length);
      render(dados);
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
