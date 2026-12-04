(function () {
  var root = document.getElementById("conteudo");
  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var meta = dados.metadados;
      var agora = new Date();
      var abertas = dados.oportunidades || [];
      var proximos = NICAP.ordenarPorPrazo(abertas, agora).filter(function (op) {
        return NICAP.classificarPrazo(op.prazo, agora, op).urgente;
      });
      var urgentes = proximos.slice();
      if (!urgentes.length) {
        urgentes = NICAP.ordenarPorPrazo(abertas, agora).slice(0, 6);
      }
      var faixa = proximos.slice(0, 8);
      if (!faixa.length) {
        faixa = NICAP.ordenarPorPrazo(abertas, agora).slice(0, 6);
      }
      document.getElementById("vence-em-breve").innerHTML = faixa.length
        ? faixa.map(function (op) {
            return NICAP.cartaoOportunidade(op, agora, { faixa: true });
          }).join("")
        : "<p>Nenhum prazo urgente no momento.</p>";
      var cards = urgentes.slice(0, 6).map(function (op) {
        return NICAP.cartaoOportunidade(op, agora, { compacto: true, verRadar: true });
      }).join("");
      document.getElementById("data-atualizacao").textContent = NICAP.formatarDataISO(meta.data_referencia);
      document.getElementById("stat-ops").textContent = String(meta.contagens.oportunidades);
      document.getElementById("stat-proximos").textContent = String(proximos.length);
      document.getElementById("stat-confirmar").textContent = String(meta.contagens.oportunidades_a_confirmar);
      document.getElementById("stat-segmentos").textContent = String(meta.contagens.segmentos);
      document.getElementById("stat-campus").textContent = String(meta.contagens.campus);
      var statPortais = document.getElementById("stat-portais");
      if (statPortais) statPortais.textContent = String(meta.contagens.portais_monitorados);
      document.getElementById("destaques").innerHTML = cards || "<p>Nenhum prazo urgente no momento.</p>";
      document.getElementById("indice-campus").innerHTML = (meta.campus || []).map(function (campus) {
        return '<a class="chip chip-nav" href="' + NICAP.urlSite("campus/" + NICAP.slugify(campus.nome) + "/") + '">' +
          NICAP.escapeHtml(campus.nome) + "</a>";
      }).join("");
      document.getElementById("indice-segmentos").innerHTML = (meta.segmentos || []).map(function (seg) {
        return '<a class="chip chip-nav" href="' + NICAP.urlSite("segmento/" + NICAP.slugify(seg.nome) + "/") + '">' +
          NICAP.escapeHtml(seg.numero + ". " + seg.nome) + "</a>";
      }).join("");
      document.getElementById("nota-prazos").textContent = meta.nota_prazos || "";
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
