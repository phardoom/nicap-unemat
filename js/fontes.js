(function () {
  var root = document.getElementById("conteudo");

  function acessoRotulo(acesso) {
    return { carregou: "carregou", parcial: "acesso parcial", nao_carregou: "não carregou" }[acesso] || acesso;
  }

  function cartaoPortal(p) {
    var acessoClasse = "acesso-" + (p.acesso || "").replace(/\s+/g, "_");
    var idioma = NICAP.rotuloIdioma(p.idioma);
    return (
      '<article class="card portal">' +
        '<span class="prio">' + NICAP.escapeHtml(p.prioridade) + "</span>" +
        "<h3>" + NICAP.escapeHtml(p.nome) + "</h3>" +
        '<span class="acesso ' + acessoClasse + '">' + NICAP.escapeHtml(acessoRotulo(p.acesso)) + "</span>" +
        '<p class="portal-meta">' +
          '<span class="badge badge-idioma">' + NICAP.escapeHtml(idioma || "—") + "</span> " +
          '<span class="badge">' + NICAP.escapeHtml(p.bloco) + "</span>" +
        "</p>" +
        "<p>" + NICAP.escapeHtml(p.observacao || "") + "</p>" +
        '<p><a href="' + NICAP.escapeHtml(p.url) + '" rel="noopener noreferrer" target="_blank">Abrir portal</a></p>' +
      "</article>"
    );
  }

  function renderToc(dados, filtro) {
    var blocos = NICAP.blocosTematicos(dados.metadados);
    document.getElementById("toc-blocos").innerHTML = blocos.map(function (bloco) {
      var ativo = filtro === bloco.bloco ? " is-ativo" : "";
      var current = filtro === bloco.bloco ? ' aria-current="true"' : "";
      return '<a class="chip-nav' + ativo + '" href="#bloco-' + NICAP.escapeHtml(bloco.bloco) + '"' + current +
        ' data-bloco="' + NICAP.escapeHtml(bloco.bloco) + '">' +
        NICAP.escapeHtml(bloco.bloco) + " · " + NICAP.escapeHtml(bloco.nome) + "</a>";
    }).join("");
  }

  function renderPortais(dados) {
    var filtro = document.getElementById("filtro-bloco").value;
    var blocos = NICAP.blocosTematicos(dados.metadados);
    var portais = dados.metadados.portais_monitorados || [];
    renderToc(dados, filtro);
    var html = blocos.map(function (bloco) {
      if (filtro && filtro !== bloco.bloco) return "";
      var itens = portais.filter(function (p) {
        return NICAP.blocosDe(p.bloco).indexOf(bloco.bloco) !== -1;
      });
      if (!itens.length) return "";
      return (
        '<section class="bloco-portais" id="bloco-' + NICAP.escapeHtml(bloco.bloco) + '">' +
          "<h3>" + NICAP.escapeHtml(bloco.nome) + " <span class='badge'>" + NICAP.escapeHtml(bloco.bloco) + "</span></h3>" +
          "<p class='section-lead'>" + itens.length + " portal(is) neste bloco.</p>" +
          '<div class="grid grid-3">' + itens.map(cartaoPortal).join("") + "</div>" +
        "</section>"
      );
    }).join("");
    document.getElementById("lista-portais").innerHTML = html ||
      '<p class="aviso aviso-info">Nenhum portal neste bloco nesta atualização.</p>';
    var meta = document.getElementById("meta-portais");
    if (meta) {
      meta.textContent = portais.length + " portais monitorados · agrupados por bloco temático, com idioma, prioridade e status de carga.";
    }
  }

  NICAP.carregarDados()
    .then(function (dados) {
      NICAP.iniciarLayout(dados);
      var agora = new Date();
      var grupos = dados.metadados.grupos_fonte.map(function (g) {
        var ops = (dados.oportunidades || []).filter(function (op) {
          return NICAP.pertenceAoGrupo(op, g.nome);
        });
        var fontes = (g.fontes || []).map(function (f) { return "<li>" + NICAP.escapeHtml(f) + "</li>"; }).join("");
        var orgaos = (g.fontes || []).map(function (fonte) {
          var n = ops.filter(function (op) {
            return (op.orgao_vinculado || []).some(function (ov) {
              var nome = String(ov.nome || "").toLowerCase();
              var alvo = String(fonte || "").toLowerCase();
              return nome.indexOf(alvo) !== -1 || alvo.indexOf(nome) !== -1;
            });
          }).length;
          return n ? { fonte: fonte, n: n } : null;
        }).filter(Boolean);
        var orgaosHtml = orgaos.length
          ? '<p class="orgaos-grupo">Órgãos neste grupo: ' + orgaos.map(function (item) {
              return '<span class="badge">' + NICAP.escapeHtml(item.fonte) + " (" + item.n + ")</span>";
            }).join(" ") + "</p>"
          : "";
        var lista = ops.length
          ? NICAP.ordenarPorPrazo(ops, agora).map(function (op) {
              var p = NICAP.classificarPrazo(op.prazo, agora, op);
              var origem = NICAP.origemDe(op);
              return "<li><a href='radar.html#" + encodeURIComponent(op.id) + "'>" + NICAP.escapeHtml(op.titulo) +
                "</a> <span class='badge badge-" + p.chave + "'>" + NICAP.escapeHtml(p.rotulo) + "</span> " +
                "<span class='badge badge-" + origem.chave + "'>" + NICAP.escapeHtml(origem.rotulo) + "</span></li>";
            }).join("")
          : "<li>Nenhuma oportunidade aberta neste grupo nesta atualização.</li>";
        return (
          '<section class="card" id="' + NICAP.slugify(g.nome) + '">' +
            "<h2>" + NICAP.escapeHtml(g.nome) + "</h2>" +
            "<p>Fontes acompanhadas:</p><ul>" + fontes + "</ul>" +
            "<p>" + ops.length + " oportunidade(s) no radar.</p>" +
            orgaosHtml +
            '<p><a href="radar.html?grupo=' + encodeURIComponent(g.nome) + '">Filtrar no radar</a></p>' +
            "<ul>" + lista + "</ul>" +
          "</section>"
        );
      }).join("");
      document.getElementById("lista-grupos").innerHTML = grupos;

      document.getElementById("filtro-bloco").innerHTML =
        '<option value="">Todos os blocos</option>' +
        NICAP.blocosTematicos(dados.metadados).map(function (b) {
          return '<option value="' + NICAP.escapeHtml(b.bloco) + '">' +
            NICAP.escapeHtml(b.bloco + " · " + b.nome) + "</option>";
        }).join("");
      document.getElementById("filtro-bloco").addEventListener("change", function () {
        renderPortais(dados);
      });
      document.getElementById("toc-blocos").addEventListener("click", function (e) {
        var chip = e.target.closest("[data-bloco]");
        if (!chip) return;
        e.preventDefault();
        document.getElementById("filtro-bloco").value = chip.getAttribute("data-bloco");
        renderPortais(dados);
        var alvo = document.getElementById("bloco-" + chip.getAttribute("data-bloco"));
        if (alvo) alvo.scrollIntoView({ block: "start" });
      });
      renderPortais(dados);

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
