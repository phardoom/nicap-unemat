(function () {
  var root = document.getElementById("conteudo");
  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var agora = new Date();
      var html = dados.metadados.campus.map(function (campus) {
        var ops = (dados.oportunidades || []).filter(function (op) {
          return (op.campus || []).indexOf(campus.nome) !== -1;
        });
        var vocacoes = (campus.vocacoes || []).map(function (v) {
          return '<span class="vocacao">' + NICAP.escapeHtml(v) + "</span>";
        }).join("");
        var urgentes = NICAP.ordenarPorPrazo(ops, agora).filter(function (op) {
          return NICAP.classificarPrazo(op.prazo, agora, op).urgente;
        }).slice(0, 4);
        var lista = (urgentes.length ? urgentes : NICAP.ordenarPorPrazo(ops, agora).slice(0, 4)).map(function (op) {
          var p = NICAP.classificarPrazo(op.prazo, agora, op);
          return "<li><a href='" + NICAP.urlSite("radar.html#" + encodeURIComponent(op.id)) + "'>" + NICAP.escapeHtml(op.titulo) +
            "</a> <span class='badge badge-" + p.chave + "'>" + NICAP.escapeHtml(p.rotulo) + "</span></li>";
        }).join("");
        var slug = NICAP.slugify(campus.nome);
        return (
          '<article class="card" id="' + slug + '">' +
            "<h2>" + NICAP.escapeHtml(campus.nome) + "</h2>" +
            "<p><strong>Vocações:</strong> " + vocacoes + "</p>" +
            "<p>" + ops.length + " oportunidade(s) aderentes neste radar.</p>" +
            "<ul>" + lista + "</ul>" +
            '<p class="card-actions">' +
              '<a class="btn btn-primary" href="' + NICAP.urlSite("campus/" + slug + "/") + '">Página do câmpus</a>' +
              '<a class="btn btn-ghost" href="' + NICAP.urlSite("radar.html?campus=" + encodeURIComponent(campus.nome)) + '">Ver no radar</a>' +
            "</p>" +
          "</article>"
        );
      }).join("");
      document.getElementById("lista-campus").innerHTML = html;
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
