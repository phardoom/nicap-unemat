(function () {
  var pagina = window.NICAP_PAGINA || {};
  var root = document.getElementById("conteudo");

  function filtrarOps(dados) {
    var ops = dados.oportunidades || [];
    if (pagina.tipo === "campus") {
      return ops.filter(function (op) {
        return (op.campus || []).some(function (nome) {
          return NICAP.slugify(nome) === pagina.slug || nome === pagina.nome;
        });
      });
    }
    return ops.filter(function (op) {
      return (op.segmentos || []).some(function (s) {
        return NICAP.slugify(s.nome) === pagina.slug || s.nome === pagina.nome;
      });
    });
  }

  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var agora = new Date();
      var ops = NICAP.ordenarPorPrazo(filtrarOps(dados), agora);
      var countEl = document.getElementById("contagem-filtro");
      if (countEl) {
        countEl.textContent = ops.length + " oportunidade(s) aderente(s) neste radar.";
      }
      var lista = document.getElementById("lista-filtro");
      if (lista) {
        lista.innerHTML = ops.map(function (op) {
          return NICAP.cartaoOportunidade(op, agora, { compacto: true });
        }).join("") || '<p class="aviso aviso-info">Nenhuma oportunidade aberta neste recorte nesta atualização.</p>';
      }
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
