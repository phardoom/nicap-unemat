(function () {
  var root = document.getElementById("conteudo");

  function setText(id, valor) {
    var el = document.getElementById(id);
    if (el) el.textContent = valor;
  }

  function setHtml(id, html) {
    var el = document.getElementById(id);
    if (el) el.innerHTML = html;
  }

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
      setHtml("vence-em-breve", faixa.length
        ? faixa.map(function (op) {
            return NICAP.cartaoOportunidade(op, agora, { faixa: true });
          }).join("")
        : "<p>Nenhum prazo urgente no momento.</p>");
      var cards = urgentes.slice(0, 6).map(function (op) {
        return NICAP.cartaoOportunidade(op, agora, { compacto: true, verRadar: true });
      }).join("");
      var dataRef = NICAP.formatarDataISO(meta.data_referencia);
      setText("data-atualizacao", dataRef);
      setText("stat-ops", String(meta.contagens.oportunidades));
      setText("stat-proximos", String(proximos.length));
      setText("stat-portais", String(meta.contagens.portais_monitorados));
      setText("stat-atualizacao", NICAP.formatarDataCurta(meta.data_referencia) || dataRef);
      setHtml("destaques", cards || "<p>Nenhum prazo urgente no momento.</p>");
      setHtml("indice-campus", (meta.campus || []).map(function (campus) {
        return '<a class="chip chip-nav" href="' + NICAP.urlSite("campus/" + NICAP.slugify(campus.nome) + "/") + '">' +
          NICAP.escapeHtml(campus.nome) + "</a>";
      }).join(""));
      setHtml("indice-segmentos", (meta.segmentos || []).map(function (seg) {
        return '<a class="chip chip-nav" href="' + NICAP.urlSite("segmento/" + NICAP.slugify(seg.nome) + "/") + '">' +
          NICAP.escapeHtml(seg.numero + ". " + seg.nome) + "</a>";
      }).join(""));
      setText("nota-prazos", meta.nota_prazos || "");
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
