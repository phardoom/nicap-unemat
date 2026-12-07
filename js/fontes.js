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
          (p.lote ? ' <span class="badge" title="Rodada diária de varredura">lote ' + NICAP.escapeHtml(String(p.lote)) + "</span>" : "") +
        "</p>" +
        "<p>" + NICAP.escapeHtml(p.observacao || "") + "</p>" +
        '<p><a href="' + NICAP.escapeHtml(p.url) + '" rel="noopener noreferrer" target="_blank">Abrir portal</a></p>' +
      "</article>"
    );
  }

  function gruposTematicos(dados) {
    var nomes = (dados.metadados && dados.metadados.grupos_tematicos) || [];
    if (nomes.length) return nomes.slice();
    var vistos = {};
    (dados.metadados.portais_monitorados || []).forEach(function (p) {
      if (p.grupo_tematico && !vistos[p.grupo_tematico]) {
        vistos[p.grupo_tematico] = true;
        nomes.push(p.grupo_tematico);
      }
    });
    return nomes;
  }

  function idGrupoTematico(nome) {
    return "grupo-" + NICAP.slugify(nome);
  }

  function renderToc(dados, filtro) {
    var grupos = gruposTematicos(dados);
    var portais = dados.metadados.portais_monitorados || [];
    document.getElementById("toc-blocos").innerHTML = grupos.map(function (nome) {
      var n = portais.filter(function (p) { return p.grupo_tematico === nome; }).length;
      var ativo = filtro === nome ? " is-ativo" : "";
      var current = filtro === nome ? ' aria-current="true"' : "";
      return '<a class="chip-nav' + ativo + '" href="#' + idGrupoTematico(nome) + '"' + current +
        ' data-grupo-tematico="' + NICAP.escapeHtml(nome) + '">' +
        NICAP.escapeHtml(nome) + " · " + n + "</a>";
    }).join("");
  }

  function renderPortais(dados) {
    var filtro = document.getElementById("filtro-bloco").value;
    var grupos = gruposTematicos(dados);
    var portais = dados.metadados.portais_monitorados || [];
    renderToc(dados, filtro);
    var html = grupos.map(function (nome) {
      if (filtro && filtro !== nome) return "";
      var itens = portais.filter(function (p) { return p.grupo_tematico === nome; });
      if (!itens.length) return "";
      return (
        '<section class="bloco-portais" id="' + idGrupoTematico(nome) + '">' +
          "<h3>" + NICAP.escapeHtml(nome) + " <span class='badge'>" + itens.length + "</span></h3>" +
          "<p class='section-lead'>" + itens.length + " portal(is) neste grupo.</p>" +
          '<div class="grid grid-3">' + itens.map(cartaoPortal).join("") + "</div>" +
        "</section>"
      );
    }).join("");
    document.getElementById("lista-portais").innerHTML = html ||
      '<p class="aviso aviso-info">Nenhum portal neste grupo nesta atualização.</p>';
    var meta = document.getElementById("meta-portais");
    if (meta) {
      meta.textContent = portais.length + " portais monitorados · agrupados por grupo temático, com idioma, prioridade, lote e status de carga.";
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
        '<option value="">Todos os grupos</option>' +
        gruposTematicos(dados).map(function (nome) {
          return '<option value="' + NICAP.escapeHtml(nome) + '">' +
            NICAP.escapeHtml(nome) + "</option>";
        }).join("");
      document.getElementById("filtro-bloco").addEventListener("change", function () {
        renderPortais(dados);
      });
      document.getElementById("toc-blocos").addEventListener("click", function (e) {
        var chip = e.target.closest("[data-grupo-tematico]");
        if (!chip) return;
        e.preventDefault();
        document.getElementById("filtro-bloco").value = chip.getAttribute("data-grupo-tematico");
        renderPortais(dados);
        var alvo = document.getElementById(idGrupoTematico(chip.getAttribute("data-grupo-tematico")));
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
