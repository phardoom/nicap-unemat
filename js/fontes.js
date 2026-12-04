(function () {
  var root = document.getElementById("conteudo");
  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var agora = new Date();
      var grupos = dados.metadados.grupos_fonte.map(function (g) {
        var ops = (dados.oportunidades || []).filter(function (op) { return op.grupo_fonte === g.nome; });
        var fontes = (g.fontes || []).map(function (f) { return "<li>" + NICAP.escapeHtml(f) + "</li>"; }).join("");
        var lista = NICAP.ordenarPorPrazo(ops, agora).map(function (op) {
          var p = NICAP.classificarPrazo(op.prazo, agora);
          return "<li><a href='radar.html#" + encodeURIComponent(op.id) + "'>" + NICAP.escapeHtml(op.titulo) +
            "</a> <span class='badge badge-" + p.chave + "'>" + NICAP.escapeHtml(p.rotulo) + "</span></li>";
        }).join("") || "<li>Nenhuma oportunidade aberta neste grupo nesta atualização.</li>";
        return (
          '<section class="card" id="' + NICAP.slugify(g.nome) + '">' +
            "<h2>" + NICAP.escapeHtml(g.nome) + "</h2>" +
            "<p>Fontes acompanhadas:</p><ul>" + fontes + "</ul>" +
            "<p>" + ops.length + " oportunidade(s) no radar.</p>" +
            '<p><a href="radar.html?grupo=' + encodeURIComponent(g.nome) + '">Filtrar no radar</a></p>' +
            "<ul>" + lista + "</ul>" +
          "</section>"
        );
      }).join("");
      document.getElementById("lista-grupos").innerHTML = grupos;

      var portais = dados.metadados.portais_monitorados.map(function (p) {
        var acessoClasse = "acesso-" + (p.acesso || "").replace(/\s+/g, "_");
        var acessoRotulo = { carregou: "carregou", parcial: "acesso parcial", nao_carregou: "não carregou" }[p.acesso] || p.acesso;
        return (
          '<article class="card portal">' +
            '<span class="prio">' + NICAP.escapeHtml(p.prioridade) + "</span>" +
            "<h3>" + NICAP.escapeHtml(p.nome) + "</h3>" +
            '<span class="acesso ' + acessoClasse + '">' + NICAP.escapeHtml(acessoRotulo) + "</span>" +
            "<p>" + NICAP.escapeHtml(p.observacao || "") + "</p>" +
            '<p><a href="' + NICAP.escapeHtml(p.url) + '" rel="noopener noreferrer" target="_blank">Abrir portal</a></p>' +
          "</article>"
        );
      }).join("");
      document.getElementById("lista-portais").innerHTML = portais;

      var lacunas = (dados.metadados.lacunas || []).map(function (l) {
        return "<li>" + NICAP.escapeHtml(l) + "</li>";
      }).join("");
      document.getElementById("lista-lacunas").innerHTML = lacunas;
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
