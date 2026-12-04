(function () {
  var root = document.getElementById("conteudo");
  var idsFiltro = ["q", "filtro-origem", "filtro-segmento", "filtro-campus", "filtro-grupo", "filtro-bloco", "filtro-prazo", "filtro-status"];
  var hashDetalheAberto = false;

  function options(lista, valueFn, labelFn) {
    return lista.map(function (item) {
      return '<option value="' + NICAP.escapeHtml(valueFn(item)) + '">' + NICAP.escapeHtml(labelFn(item)) + "</option>";
    }).join("");
  }

  function lerFiltros() {
    return {
      busca: document.getElementById("q").value,
      origem: document.getElementById("filtro-origem").value,
      segmento: document.getElementById("filtro-segmento").value,
      campus: document.getElementById("filtro-campus").value,
      grupo: document.getElementById("filtro-grupo").value,
      bloco: document.getElementById("filtro-bloco").value,
      prazo: document.getElementById("filtro-prazo").value,
      status: document.getElementById("filtro-status").value,
    };
  }

  function rotuloSelect(id) {
    var el = document.getElementById(id);
    if (!el || !el.value) return "";
    var opt = el.options[el.selectedIndex];
    return opt ? opt.textContent : el.value;
  }

  function chipsAtivos() {
    var filtros = lerFiltros();
    var chips = [];
    if (filtros.busca) chips.push({ id: "q", label: "Busca: " + filtros.busca });
    if (filtros.origem) chips.push({ id: "filtro-origem", label: rotuloSelect("filtro-origem") });
    if (filtros.segmento) chips.push({ id: "filtro-segmento", label: rotuloSelect("filtro-segmento") });
    if (filtros.campus) chips.push({ id: "filtro-campus", label: rotuloSelect("filtro-campus") });
    if (filtros.grupo) chips.push({ id: "filtro-grupo", label: rotuloSelect("filtro-grupo") });
    if (filtros.bloco) chips.push({ id: "filtro-bloco", label: rotuloSelect("filtro-bloco") });
    if (filtros.prazo) chips.push({ id: "filtro-prazo", label: rotuloSelect("filtro-prazo") });
    if (filtros.status) chips.push({ id: "filtro-status", label: rotuloSelect("filtro-status") });
    var host = document.getElementById("chips-ativos");
    host.innerHTML = chips.map(function (c) {
      return '<button type="button" class="chip-ativo" data-limpar-filtro="' + NICAP.escapeHtml(c.id) + '">' +
        NICAP.escapeHtml(c.label) + " ×</button>";
    }).join("");
  }

  function render(dados) {
    var agora = new Date();
    var filtradas = NICAP.ordenarPorPrazo(NICAP.filtrar(dados.oportunidades, lerFiltros(), agora), agora);
    var meta = document.getElementById("resultado-meta");
    meta.textContent = filtradas.length + " oportunidade(s) encontrada(s) · prazos classificados em " + agora.toLocaleString("pt-BR");
    chipsAtivos();
    document.getElementById("lista").innerHTML = filtradas.map(function (op) {
      return NICAP.cartaoOportunidade(op, agora, { compacto: true });
    }).join("") || '<p class="aviso aviso-info">Nenhuma oportunidade com esses filtros.</p>';

    var hash = decodeURIComponent((location.hash || "").replace(/^#/, ""));
    if (hash) {
      var alvo = document.getElementById(hash);
      if (alvo) alvo.scrollIntoView({ block: "start" });
      if (!hashDetalheAberto) {
        hashDetalheAberto = true;
        var opHash = (dados.oportunidades || []).filter(function (op) { return op.id === hash; })[0];
        if (opHash) NICAP.abrirDetalhe(opHash, agora);
      }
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
      var mapa = {
        segmento: "filtro-segmento",
        campus: "filtro-campus",
        grupo: "filtro-grupo",
        bloco: "filtro-bloco",
        prazo: "filtro-prazo",
        status: "filtro-status",
        origem: "filtro-origem",
        q: "q",
      };
      ["segmento", "campus", "grupo", "bloco", "prazo", "status", "origem", "q"].forEach(function (chave) {
        if (params.get(chave)) document.getElementById(mapa[chave]).value = params.get(chave);
      });

      idsFiltro.forEach(function (id) {
        document.getElementById(id).addEventListener("input", function () { render(dados); });
        document.getElementById(id).addEventListener("change", function () { render(dados); });
      });
      document.getElementById("limpar").addEventListener("click", function () {
        idsFiltro.forEach(function (id) { document.getElementById(id).value = ""; });
        if (history.replaceState) history.replaceState(null, "", "radar.html");
        render(dados);
      });
      document.getElementById("chips-ativos").addEventListener("click", function (e) {
        var btn = e.target.closest("[data-limpar-filtro]");
        if (!btn) return;
        var id = btn.getAttribute("data-limpar-filtro");
        var el = document.getElementById(id);
        if (el) el.value = "";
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
