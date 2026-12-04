(function () {
  var root = document.getElementById("conteudo");
  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var agora = new Date();
      var html = dados.metadados.segmentos.map(function (seg) {
        var ops = (dados.oportunidades || []).filter(function (op) {
          return (op.segmentos || []).some(function (s) { return s.numero === seg.numero; });
        });
        var lista = NICAP.ordenarPorPrazo(ops, agora).map(function (op) {
          var p = NICAP.classificarPrazo(op.prazo, agora, op);
          var verif = NICAP.statusVerificacao(op);
          return (
            "<li>" +
              '<a href="' + NICAP.urlSite("radar.html#" + encodeURIComponent(op.id)) + '">' + NICAP.escapeHtml(op.titulo) + "</a> " +
              '<span class="badge badge-' + p.chave + '">' + NICAP.escapeHtml(p.rotulo) + "</span> " +
              (verif.chave === "a_confirmar" ? '<span class="badge badge-a_confirmar">A confirmar</span>' : "") +
            "</li>"
          );
        }).join("") || "<li>Nenhuma oportunidade aberta neste segmento nesta atualização.</li>";
        var slug = NICAP.slugify(seg.nome);
        return (
          '<section class="card" id="' + slug + '">' +
            "<h2>" + seg.numero + ". " + NICAP.escapeHtml(seg.nome) + "</h2>" +
            "<p>" + ops.length + " oportunidade(s) no radar.</p>" +
            '<p class="card-actions">' +
              '<a class="btn btn-primary" href="' + NICAP.urlSite("segmento/" + slug + "/") + '">Página do segmento</a>' +
              '<a class="btn btn-ghost" href="' + NICAP.urlSite("radar.html?segmento=" + encodeURIComponent(seg.numero)) + '">Filtrar no radar</a>' +
            "</p>" +
            "<ul>" + lista + "</ul>" +
          "</section>"
        );
      }).join("");
      document.getElementById("lista-segmentos").innerHTML = html;
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
