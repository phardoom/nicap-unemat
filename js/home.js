(function () {
  var root = document.getElementById("conteudo");
  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var meta = dados.metadados;
      var agora = new Date();
      var abertas = dados.oportunidades || [];
      var urgentes = NICAP.ordenarPorPrazo(abertas, agora).filter(function (op) {
        var p = NICAP.classificarPrazo(op.prazo, agora, op);
        return p.urgente || p.chave === "encerrado";
      }).slice(0, 6);
      if (!urgentes.length) {
        urgentes = NICAP.ordenarPorPrazo(abertas, agora).slice(0, 6);
      }
      var cards = urgentes.map(function (op) {
        return NICAP.cartaoOportunidade(op, agora, { compacto: true });
      }).join("");
      document.getElementById("data-atualizacao").textContent = NICAP.formatarDataISO(meta.data_referencia);
      document.getElementById("stat-ops").textContent = String(meta.contagens.oportunidades);
      document.getElementById("stat-confirmar").textContent = String(meta.contagens.oportunidades_a_confirmar);
      document.getElementById("stat-segmentos").textContent = String(meta.contagens.segmentos);
      document.getElementById("stat-campus").textContent = String(meta.contagens.campus);
      var statPortais = document.getElementById("stat-portais");
      if (statPortais) statPortais.textContent = String(meta.contagens.portais_monitorados);
      document.getElementById("destaques").innerHTML = cards || "<p>Nenhum prazo urgente no momento.</p>";
      document.getElementById("nota-prazos").textContent = meta.nota_prazos || "";
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
