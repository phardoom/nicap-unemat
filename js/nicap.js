(function (global) {
  "use strict";

  var CONFIG = global.NICAP_CONFIG || {};
  var DIAS_PROXIMO = CONFIG.DIAS_PRAZO_PROXIMO || 7;
  var TOTAL_CAMPUS = CONFIG.TOTAL_CAMPUS || 13;
  var FUSO_PADRAO = "America/Cuiaba";
  var CREDITO_RODAPE = "Desenvolvido por Me. Raphael Monteiro Pires - Agente Universitário";
  var TEMA_CHAVE = "nicap-tema";

  var cache = null;
  var fusoAtivo = FUSO_PADRAO;
  var dadosLayout = { oportunidades: [] };
  var cartoesLigados = false;
  var SITE_URL = (CONFIG.SITE_URL || "https://phardoom.github.io/nicap-unemat").replace(/\/+$/, "");

  function urlSite(path) {
    var alvo = String(path || "").replace(/^\/+/, "");
    var base = String(CONFIG.BASE || "").replace(/\/+$/, "");
    if (!base) return alvo;
    return base + "/" + alvo;
  }

  function formatarDataCurta(iso) {
    if (!iso) return "";
    var p = String(iso).slice(0, 10).split("-");
    if (p.length !== 3) return "";
    return p[2] + "/" + p[1];
  }

  function diasDesde(iso, agora) {
    if (!iso) return null;
    agora = agora || new Date();
    var dia = String(iso).slice(0, 10);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(dia)) return null;
    var a = dataNoFuso(agora, fusoAtivo);
    var da = new Date(a + "T00:00:00Z").getTime();
    var db = new Date(dia + "T00:00:00Z").getTime();
    return Math.round((da - db) / 86400000);
  }

  function htmlSeloVerificado(op, agora) {
    if (!op || !op.verificado_em) return "";
    var rotulo = formatarDataCurta(op.verificado_em);
    if (!rotulo) return "";
    var dias = diasDesde(op.verificado_em, agora);
    var antigo = dias !== null && dias > 7;
    return '<span class="selo-verificado' + (antigo ? " is-antigo" : "") + '">Verificado em ' + escapeHtml(rotulo) + "</span>";
  }

  function htmlBadgeProrrogado(op) {
    if (!op || !op.prorrogado) return "";
    var antes = formatarDataCurta(op.prazo_original);
    return '<span class="badge badge-prorrogado">Prorrogado' +
      (antes ? " · antes: " + escapeHtml(antes) : "") + "</span>";
  }

  function valorFicha(op) {
    var vp = op && op.valor_por_proposta;
    if (vp && typeof vp === "object" && vp.texto) return vp.texto;
    if (typeof vp === "string" && vp) return vp;
    return op && op.valor_texto ? op.valor_texto : "não informado no edital";
  }

  function contrapartidaFicha(op) {
    var c = op && op.contrapartida;
    if (!c) return "não informado no edital";
    if (typeof c === "string") return c;
    var status = c.status || "não informado";
    var detalhe = c.detalhe || "";
    if (detalhe && detalhe !== status) return status + " — " + detalhe;
    return status;
  }

  function htmlEtapas(etapas) {
    etapas = etapas || [];
    if (!etapas.length) {
      return '<p class="meta-line"><strong>Etapas:</strong> não informado no edital</p>';
    }
    var itens = etapas.map(function (e) {
      var data = e && e.data ? formatarDataCurta(e.data) : "sem data no edital";
      return "<li><span class=\"etapa-data\">" + escapeHtml(data) + "</span> " +
        escapeHtml((e && e.nome) || "Etapa") + "</li>";
    }).join("");
    return '<div class="etapas-ficha"><strong>Etapas</strong><ol class="timeline-etapas">' + itens + "</ol></div>";
  }

  function htmlCalendario(relPath) {
    var rel = String(relPath || "calendarios/prazos.ics").replace(/^\/+/, "");
    var ics = SITE_URL + "/" + rel;
    var webcal = ics.replace(/^https:/, "webcal:");
    var gcal = "https://calendar.google.com/calendar/r?cid=" + encodeURIComponent(webcal);
    return (
      '<aside class="calendario-cta" aria-label="Assinar calendário de prazos">' +
        '<div class="cta-row">' +
          '<a class="btn btn-primary" href="' + escapeHtml(webcal) + '">Assinar no calendário</a>' +
          '<a class="btn btn-ghost" href="' + escapeHtml(gcal) + '" rel="noopener noreferrer" target="_blank">Assinar no Google Agenda</a>' +
          '<a class="btn btn-ghost" href="' + escapeHtml(urlSite(rel)) + '">Baixar .ics</a>' +
        "</div>" +
        '<p class="ajuda-calendario">O feed inclui os prazos e as etapas com data como eventos de dia inteiro, com lembrete 7 dias antes. No Apple Calendar e no Outlook, use «Assinar no calendário». No Google, use «Assinar no Google Agenda».</p>' +
      "</aside>"
    );
  }

  function pad2(n) {
    return String(n).padStart(2, "0");
  }

  function partesNoFuso(date, tz) {
    var parts = new Intl.DateTimeFormat("en-US", {
      timeZone: tz || FUSO_PADRAO,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hourCycle: "h23",
    }).formatToParts(date);
    var mapa = {};
    parts.forEach(function (p) {
      mapa[p.type] = p.value;
    });
    return mapa;
  }

  function stampLocal(partes) {
    return partes.year + partes.month + partes.day + "T" + partes.hour + partes.minute + partes.second;
  }

  function datasGoogleAgenda(prazo) {
    if (!prazo) return null;
    var texto = String(prazo).trim();
    if (!texto) return null;
    if (/^\d{4}-\d{2}-\d{2}$/.test(texto)) {
      var p = texto.split("-");
      var inicio = p[0] + p[1] + p[2];
      var d = new Date(Date.UTC(Number(p[0]), Number(p[1]) - 1, Number(p[2]) + 1));
      var fim = String(d.getUTCFullYear()) + pad2(d.getUTCMonth() + 1) + pad2(d.getUTCDate());
      return { dates: inicio + "/" + fim, timed: false };
    }
    if (!/^\d{4}-\d{2}-\d{2}T/.test(texto)) return null;
    var data = new Date(texto);
    if (isNaN(data.getTime())) return null;
    var ini = stampLocal(partesNoFuso(data, FUSO_PADRAO));
    var fim = stampLocal(partesNoFuso(new Date(data.getTime() + 3600000), FUSO_PADRAO));
    return { dates: ini + "/" + fim, timed: true };
  }

  function detalhesGoogleAgenda(op) {
    var valor = valorFicha(op);
    var contrapartida = contrapartidaFicha(op);
    var edital = (op && (op.link_edital_pdf || op.link_oficial)) || "";
    var ficha = SITE_URL + "/radar.html#" + encodeURIComponent((op && op.id) || "");
    var linhas = [
      "Órgão: " + ((op && op.orgao) || "não informado no edital"),
      "Valor por proposta: " + valor,
      "Contrapartida: " + contrapartida,
      "Proponente UNEMAT: " + ((op && op.proponente_unemat) || "não informado no edital"),
      "Edital: " + edital,
      "Ficha: " + ficha,
    ];
    var etapas = (op && op.etapas) || [];
    if (etapas.length) {
      linhas.push("");
      linhas.push("Etapas:");
      etapas.forEach(function (e) {
        if (!e) return;
        linhas.push("- " + (e.data || "sem data") + ": " + (e.nome || "Etapa"));
      });
    }
    return linhas.join("\n");
  }

  function urlGoogleAgendaEvento(op) {
    if (!op || op.fluxo_continuo) return null;
    var datas = datasGoogleAgenda(op.prazo);
    if (!datas) return null;
    var titulo = op.titulo || op.id || "Oportunidade NICAP";
    var location = op.orgao || op.link_oficial || op.link_edital_pdf || "";
    var params = [
      ["action", "TEMPLATE"],
      ["text", titulo],
      ["dates", datas.dates],
      ["details", detalhesGoogleAgenda(op)],
      ["location", location],
    ];
    if (datas.timed) params.push(["ctz", FUSO_PADRAO]);
    var query = params.map(function (par) {
      return par[0] + "=" + encodeURIComponent(par[1]);
    }).join("&");
    return "https://calendar.google.com/calendar/render?" + query;
  }

  function htmlBotaoGoogleAgenda(op) {
    var url = urlGoogleAgendaEvento(op);
    if (!url) {
      return '<button type="button" class="btn btn-ghost" disabled title="prazo a confirmar" aria-label="Adicionar ao Google Agenda (prazo a confirmar)">Adicionar ao Google Agenda</button>';
    }
    return '<a class="btn btn-ghost" href="' + escapeHtml(url) + '" rel="noopener noreferrer" target="_blank">Adicionar ao Google Agenda</a>';
  }

  function dataNoFuso(date, tz) {
    return new Intl.DateTimeFormat("en-CA", {
      timeZone: tz || fusoAtivo || FUSO_PADRAO,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(date);
  }

  function slugify(texto) {
    return String(texto || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
  }

  function tagSegmento(nome) {
    return "segmento-" + slugify(nome);
  }

  function tagCampus(nome) {
    return "campus-" + slugify(nome);
  }

  function parsePrazo(prazo) {
    if (!prazo) return null;
    if (/^\d{4}-\d{2}-\d{2}$/.test(prazo)) {
      return new Date(prazo + "T23:59:59-04:00");
    }
    var data = new Date(prazo);
    return isNaN(data.getTime()) ? null : data;
  }

  function classificarPrazo(prazo, agora, op) {
    agora = agora || new Date();
    if (op && op.fluxo_continuo) {
      return { chave: "continuo", rotulo: "Fluxo contínuo", urgente: false, encerrado: false, dias: null };
    }
    var tz = fusoAtivo || FUSO_PADRAO;
    var data = parsePrazo(prazo);
    if (!data) {
      return { chave: "sem_prazo", rotulo: "Sem prazo informado", urgente: false, encerrado: false, dias: null };
    }
    if (data.getTime() < agora.getTime()) {
      return { chave: "encerrado", rotulo: "Prazo encerrado", urgente: false, encerrado: true, dias: 0 };
    }
    var diaAgora = dataNoFuso(agora, tz);
    var diaPrazo = dataNoFuso(data, tz);
    if (diaAgora === diaPrazo) {
      return { chave: "hoje", rotulo: "Encerra hoje", urgente: true, encerrado: false, dias: 0 };
    }
    var dias = Math.round(
      (new Date(diaPrazo + "T00:00:00Z").getTime() - new Date(diaAgora + "T00:00:00Z").getTime()) / 86400000
    );
    if (dias <= DIAS_PROXIMO) {
      return {
        chave: "proximo",
        rotulo: "Encerra em " + dias + (dias === 1 ? " dia" : " dias"),
        urgente: true,
        encerrado: false,
        dias: dias,
      };
    }
    return {
      chave: "aberto",
      rotulo: "Aberto · " + dias + " dias",
      urgente: false,
      encerrado: false,
      dias: dias,
    };
  }

  function formatarDataISO(iso) {
    if (!iso) return "—";
    var p = String(iso).slice(0, 10).split("-");
    if (p.length !== 3) return iso;
    var meses = [
      "janeiro", "fevereiro", "março", "abril", "maio", "junho",
      "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
    ];
    return p[2].replace(/^0/, "") + " de " + meses[Number(p[1]) - 1] + " de " + p[0];
  }

  function campusTexto(lista) {
    lista = lista || [];
    if (!lista.length) return "—";
    if (lista.length >= TOTAL_CAMPUS) return "Todos os câmpus";
    return lista.join(", ");
  }

  function statusVerificacao(op) {
    return op.status_verificacao === "a_confirmar"
      ? { chave: "a_confirmar", rotulo: "A confirmar" }
      : { chave: "verificado", rotulo: "Verificado" };
  }

  function gruposFonte(op) {
    var lista = op && op.grupos_fonte;
    if (Array.isArray(lista) && lista.length) return lista;
    return op && op.grupo_fonte ? [op.grupo_fonte] : [];
  }

  function pertenceAoGrupo(op, nome) {
    return gruposFonte(op).indexOf(nome) !== -1;
  }

  function origemDe(op) {
    var grupo = gruposFonte(op).join(" ").toLowerCase();
    var bloco = String(op && op.bloco || "").toLowerCase();
    if (grupo.indexOf("internacional") !== -1 || bloco.indexOf("t12u") !== -1) {
      return { chave: "internacional", rotulo: "Internacional" };
    }
    return { chave: "nacional", rotulo: "Nacional" };
  }

  function escapeHtml(valor) {
    return String(valor == null ? "" : valor)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function ordenarPorPrazo(lista, agora) {
    agora = agora || new Date();
    return lista.slice().sort(function (a, b) {
      var ca = classificarPrazo(a.prazo, agora, a);
      var cb = classificarPrazo(b.prazo, agora, b);
      var rank = function (c) {
        if (c.chave === "continuo" || c.chave === "sem_prazo") return 2;
        return 0;
      };
      var ra = rank(ca);
      var rb = rank(cb);
      if (ra !== rb) return ra - rb;
      var da = parsePrazo(a.prazo);
      var db = parsePrazo(b.prazo);
      if (!da && !db) return 0;
      if (!da) return 1;
      if (!db) return -1;
      return da.getTime() - db.getTime();
    });
  }

  function carregarDados() {
    if (cache) return Promise.resolve(cache);
    return fetch(CONFIG.DATA_URL || "data/oportunidades.json", { cache: "no-cache" })
      .then(function (res) {
        if (!res.ok) throw new Error("Não foi possível carregar o radar.");
        return res.json();
      })
      .then(function (dados) {
        cache = dados;
        if (dados.metadados && dados.metadados.fuso_usuario) {
          fusoAtivo = dados.metadados.fuso_usuario;
        }
        return dados;
      });
  }

  function filtrar(oportunidades, filtros, agora) {
    filtros = filtros || {};
    agora = agora || new Date();
    var busca = (filtros.busca || "").trim().toLowerCase();
    return oportunidades.filter(function (op) {
      var prazo = classificarPrazo(op.prazo, agora, op);
      if (filtros.segmento) {
        var temSeg = (op.segmentos || []).some(function (s) {
          return String(s.numero) === String(filtros.segmento) || s.nome === filtros.segmento;
        });
        if (!temSeg) return false;
      }
      if (filtros.campus && (op.campus || []).indexOf(filtros.campus) === -1) return false;
      if (filtros.grupo && !pertenceAoGrupo(op, filtros.grupo)) return false;
      if (filtros.bloco) {
        var blocosOp = String(op.bloco || "").split(",").map(function (s) { return s.trim(); });
        if (blocosOp.indexOf(filtros.bloco) === -1) return false;
      }
      if (filtros.origem && origemDe(op).chave !== filtros.origem) return false;
      if (filtros.status) {
        var st = op.status_verificacao === "a_confirmar" ? "a_confirmar" : "verificado";
        if (st !== filtros.status) return false;
      }
      if (filtros.prazo) {
        if (filtros.prazo === "abertos" && prazo.encerrado) return false;
        if (filtros.prazo === "encerrados" && !prazo.encerrado) return false;
        if (filtros.prazo === "urgentes" && !prazo.urgente) return false;
        if (filtros.prazo === "hoje" && prazo.chave !== "hoje") return false;
        if (filtros.prazo === "proximos" && prazo.chave !== "proximo" && prazo.chave !== "hoje") return false;
        if (filtros.prazo === "continuo" && prazo.chave !== "continuo") return false;
      }
      if (busca) {
        var blob = [
          op.titulo, op.orgao, op.resumo, op.elegibilidade, op.valor_texto, op.grupo_fonte,
          gruposFonte(op).join(" "),
          (op.orgao_vinculado || []).map(function (ov) { return ov.nome; }).join(" "),
          (op.segmentos || []).map(function (s) { return s.nome; }).join(" "),
          (op.campus || []).join(" "),
        ].join(" ").toLowerCase();
        if (blob.indexOf(busca) === -1) return false;
      }
      return true;
    });
  }

  function chipsSegmentos(segmentos) {
    return (segmentos || [])
      .map(function (s) {
        return '<a class="chip" href="' + urlSite("segmento/" + slugify(s.nome) + "/") + '">' +
          escapeHtml(s.nome) + "</a>";
      })
      .join("");
  }

  function cartaoOportunidade(op, agora, opcoes) {
    opcoes = opcoes || {};
    agora = agora || new Date();
    var prazo = classificarPrazo(op.prazo, agora, op);
    var verif = statusVerificacao(op);
    var origem = origemDe(op);
    var classes = ["card", "card-op"];
    if (prazo.urgente) classes.push("is-urgente");
    if (prazo.encerrado) classes.push("is-encerrado");
    if (verif.chave === "a_confirmar") classes.push("is-confirmar");
    var prioridade = op.prioridade ? '<span class="badge badge-prio">' + escapeHtml(op.prioridade) + "</span>" : "";
    var compacto = opcoes.compacto || opcoes.faixa;
    var corpoExtra = compacto
      ? ""
      : '<p class="card-resumo">' + escapeHtml(op.resumo || "") + "</p>" +
        '<p class="meta-line"><strong>Papel da UNEMAT:</strong> ' + escapeHtml(op.elegibilidade || "—") + "</p>" +
        '<p class="meta-line"><strong>Câmpus:</strong> ' + escapeHtml(campusTexto(op.campus)) + "</p>";
    return (
      '<article class="' + classes.join(" ") + '" id="' + escapeHtml(op.id) + '" data-id="' + escapeHtml(op.id) + '">' +
        '<div class="card-top">' +
          '<span class="badge badge-' + prazo.chave + '">' + escapeHtml(prazo.rotulo) + "</span>" +
          '<span class="badge badge-' + origem.chave + '">' + escapeHtml(origem.rotulo) + "</span>" +
          '<span class="badge badge-' + verif.chave + '">' + escapeHtml(verif.rotulo) + "</span>" +
          htmlBadgeProrrogado(op) +
          prioridade +
          htmlSeloVerificado(op, agora) +
        "</div>" +
        "<h3>" + escapeHtml(op.titulo) + "</h3>" +
        '<p class="card-org">' + escapeHtml(op.orgao || "") + " · " + escapeHtml(gruposFonte(op).join(" · ")) + "</p>" +
        '<p class="card-prazo"><strong>Prazo:</strong> ' + escapeHtml(op.prazo_texto || "não informado") + "</p>" +
        '<p class="card-valor"><strong>Valor:</strong> ' + escapeHtml(op.valor_texto || "não publicado neste radar") + "</p>" +
        '<div class="chip-row">' + chipsSegmentos(op.segmentos) + "</div>" +
        corpoExtra +
        '<p class="card-actions">' +
          '<button type="button" class="btn btn-ghost" data-detalhe="' + escapeHtml(op.id) + '">Ver detalhe</button>' +
          '<a class="btn btn-primary" href="' + escapeHtml(op.link_oficial) + '" rel="noopener noreferrer" target="_blank">Link oficial</a>' +
          htmlBotaoGoogleAgenda(op) +
          (opcoes.verRadar ? '<a class="btn btn-ghost" href="' + urlSite("radar.html#" + encodeURIComponent(op.id)) + '">Ver no radar</a>' : "") +
        "</p>" +
      "</article>"
    );
  }

  function htmlDetalhe(op, agora) {
    agora = agora || new Date();
    var prazo = classificarPrazo(op.prazo, agora, op);
    var verif = statusVerificacao(op);
    var origem = origemDe(op);
    var prioridade = op.prioridade ? '<span class="badge badge-prio">' + escapeHtml(op.prioridade) + "</span>" : "";
    var pdf = op.link_edital_pdf || op.link_oficial;
    return (
      '<div class="modal-inner">' +
        '<div class="modal-topo">' +
          '<div class="card-top">' +
            '<span class="badge badge-' + prazo.chave + '">' + escapeHtml(prazo.rotulo) + "</span>" +
            '<span class="badge badge-' + origem.chave + '">' + escapeHtml(origem.rotulo) + "</span>" +
            '<span class="badge badge-' + verif.chave + '">' + escapeHtml(verif.rotulo) + "</span>" +
            htmlBadgeProrrogado(op) +
            prioridade +
            htmlSeloVerificado(op, agora) +
          "</div>" +
          '<button type="button" class="modal-fechar" data-fechar aria-label="Fechar detalhe">×</button>' +
        "</div>" +
        "<h2 id=\"titulo-detalhe\">" + escapeHtml(op.titulo) + "</h2>" +
        '<dl class="ficha-op">' +
          "<div><dt>Órgão</dt><dd>" + escapeHtml(op.orgao || "não informado no edital") + "</dd></div>" +
          "<div><dt>Valor por proposta</dt><dd>" + escapeHtml(valorFicha(op)) + "</dd></div>" +
          "<div><dt>Contrapartida</dt><dd>" + escapeHtml(contrapartidaFicha(op)) + "</dd></div>" +
          "<div><dt>Quem propõe pela UNEMAT</dt><dd>" + escapeHtml(op.proponente_unemat || "não informado no edital") + "</dd></div>" +
          "<div><dt>Prazo</dt><dd>" + escapeHtml(op.prazo_texto || "não informado") + "</dd></div>" +
        "</dl>" +
        htmlEtapas(op.etapas) +
        '<p class="card-resumo">' + escapeHtml(op.resumo || "") + "</p>" +
        '<p class="meta-line"><strong>Papel da UNEMAT:</strong> ' + escapeHtml(op.elegibilidade || "—") + "</p>" +
        '<p class="meta-line"><strong>Câmpus:</strong> ' + escapeHtml(campusTexto(op.campus)) + "</p>" +
        '<div class="chip-row">' + chipsSegmentos(op.segmentos) + "</div>" +
        '<p class="card-actions">' +
          '<a class="btn btn-primary" href="' + escapeHtml(pdf) + '" rel="noopener noreferrer" target="_blank">Abrir edital (PDF)</a>' +
          '<a class="btn btn-ghost" href="' + escapeHtml(op.link_oficial) + '" rel="noopener noreferrer" target="_blank">Página oficial</a>' +
          htmlBotaoGoogleAgenda(op) +
          '<a class="btn btn-ghost" href="' + urlSite("radar.html#" + encodeURIComponent(op.id)) + '">Abrir no radar</a>' +
        "</p>" +
      "</div>"
    );
  }

  function garantirDialog() {
    var dlg = document.getElementById("detalhe-op");
    if (dlg) return dlg;
    dlg = document.createElement("dialog");
    dlg.id = "detalhe-op";
    dlg.className = "modal-op";
    dlg.setAttribute("aria-labelledby", "titulo-detalhe");
    document.body.appendChild(dlg);
    dlg.addEventListener("click", function (e) {
      if (e.target === dlg && typeof dlg.close === "function") dlg.close();
    });
    return dlg;
  }

  function abrirDetalhe(op, agora) {
    if (!op) return;
    var dlg = garantirDialog();
    dlg.innerHTML = htmlDetalhe(op, agora);
    var fechar = dlg.querySelector("[data-fechar]");
    if (fechar) {
      fechar.addEventListener("click", function () {
        if (typeof dlg.close === "function") dlg.close();
        else dlg.removeAttribute("open");
      });
    }
    if (typeof dlg.showModal === "function") dlg.showModal();
    else dlg.setAttribute("open", "");
  }

  function navLinks() {
    var telegram = CONFIG.TELEGRAM_URL || "https://t.me/NicapUnemat_bot";
    return [
      { href: urlSite("index.html"), id: "inicio", label: "Início" },
      { href: urlSite("radar.html"), id: "radar", label: "Radar" },
      { href: urlSite("segmentos.html"), id: "segmentos", label: "Segmentos" },
      { href: urlSite("campus.html"), id: "campus", label: "Câmpus" },
      { href: urlSite("fontes.html"), id: "fontes", label: "Fontes" },
      { href: telegram, id: "telegram", label: "Telegram", externo: true, destaque: true },
    ];
  }

  function paginaAtual() {
    var path = (location.pathname || "").toLowerCase();
    if (path.indexOf("/campus/") !== -1) return "campus";
    if (path.indexOf("/segmento/") !== -1) return "segmentos";
    var file = (path.split("/").pop() || "index.html");
    if (!file || file === "") return "inicio";
    if (file === "index.html" || file === "/") return "inicio";
    return file.replace(".html", "");
  }

  function montarCabecalho() {
    var atual = paginaAtual();
    var links = navLinks()
      .map(function (l) {
        var ativo = !l.externo && l.id === atual ? ' aria-current="page"' : "";
        var extra = l.externo ? ' rel="noopener noreferrer" target="_blank"' : "";
        var cls = l.destaque ? ' class="nav-cta"' : "";
        return "<a href=\"" + l.href + "\"" + cls + ativo + extra + ">" + l.label + "</a>";
      })
      .join("");
    var temaEscuro = document.documentElement.getAttribute("data-tema") === "escuro";
    return (
      '<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>' +
      '<header class="site-header">' +
        '<div class="flag-bar" aria-hidden="true"></div>' +
        '<div class="header-inner">' +
          '<a class="brand" href="' + urlSite("index.html") + '">' +
            '<img class="brand-brasao" src="' + urlSite("assets/brasao-unemat.png") + '" width="52" height="56" alt="Brasão da Universidade do Estado de Mato Grosso">' +
            '<span class="brand-text">' +
              "<strong>NICAP</strong>" +
              "<small>Núcleo de Inteligência e Captação de Recursos · UNEMAT</small>" +
            "</span>" +
          "</a>" +
          '<nav id="menu-principal" class="site-nav" aria-label="Principal">' + links + "</nav>" +
          '<div class="header-actions">' +
            '<button class="tema-toggle" type="button" aria-pressed="' + (temaEscuro ? "true" : "false") + '" aria-label="' +
              (temaEscuro ? "Ativar tema claro" : "Ativar tema escuro") + '">' +
              (temaEscuro ? "Tema claro" : "Tema escuro") +
            "</button>" +
            '<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="menu-principal">Menu</button>' +
          "</div>" +
        "</div>" +
      "</header>"
    );
  }

  function montarRodape(dados) {
    var data = dados && dados.metadados ? formatarDataISO(dados.metadados.data_referencia) : "";
    var telegram = CONFIG.TELEGRAM_URL || "https://t.me/NicapUnemat_bot";
    return (
      '<footer class="site-footer">' +
        '<div class="footer-inner">' +
          '<div class="footer-marca">' +
            '<img src="' + urlSite("assets/brasao-unemat.png") + '" width="48" height="52" alt="">' +
            "<p><strong>NICAP</strong> — Núcleo de Inteligência e Captação de Recursos da Universidade do Estado de Mato Grosso (UNEMAT).</p>" +
          "</div>" +
          "<p>Conteúdo em português do Brasil. Atualização do radar: " + escapeHtml(data) + ".</p>" +
          '<p><a href="' + escapeHtml(telegram) + '" rel="noopener noreferrer" target="_blank">Alertas no Telegram @NicapUnemat_bot</a> · ' +
          '<a href="https://www.unemat.br/" rel="noopener noreferrer" target="_blank">unemat.br</a></p>' +
          '<p class="credito">' + escapeHtml(CREDITO_RODAPE) + "</p>" +
        "</div>" +
      "</footer>"
    );
  }

  function ligarMenu() {
    var btn = document.querySelector(".nav-toggle");
    var nav = document.getElementById("menu-principal");
    if (!btn || !nav) return;
    btn.addEventListener("click", function () {
      var aberto = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!aberto));
      nav.classList.toggle("is-open", !aberto);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        btn.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      }
    });
  }

  function aplicarTema(tema, persistir) {
    if (tema === "escuro") document.documentElement.setAttribute("data-tema", "escuro");
    else document.documentElement.removeAttribute("data-tema");
    if (persistir) {
      try { localStorage.setItem(TEMA_CHAVE, tema); } catch (e) { /* ignore */ }
    }
    var btn = document.querySelector(".tema-toggle");
    if (btn) {
      var escuro = tema === "escuro";
      btn.setAttribute("aria-pressed", escuro ? "true" : "false");
      btn.setAttribute("aria-label", escuro ? "Ativar tema claro" : "Ativar tema escuro");
      btn.textContent = escuro ? "Tema claro" : "Tema escuro";
    }
  }

  function ligarTema() {
    var btn = document.querySelector(".tema-toggle");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var atual = document.documentElement.getAttribute("data-tema") === "escuro" ? "escuro" : "claro";
      aplicarTema(atual === "escuro" ? "claro" : "escuro", true);
    });
  }

  function ligarCartoes() {
    if (cartoesLigados) return;
    cartoesLigados = true;
    document.body.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-detalhe]");
      if (!btn) return;
      var id = btn.getAttribute("data-detalhe");
      var lista = (dadosLayout && dadosLayout.oportunidades) || [];
      var op = lista.filter(function (item) { return item.id === id; })[0];
      if (op) abrirDetalhe(op);
    });
  }

  function iniciarLayout(dados) {
    dadosLayout = dados || dadosLayout;
    var headerHost = document.querySelector("[data-nicap-header]");
    var footerHost = document.querySelector("[data-nicap-footer]");
    if (headerHost) headerHost.outerHTML = montarCabecalho();
    if (footerHost) footerHost.outerHTML = montarRodape(dados);
    ligarMenu();
    ligarTema();
    ligarCartoes();
  }

  function mostrarErro(el, erro) {
    if (!el) return;
    el.innerHTML =
      '<div class="aviso aviso-erro" role="alert">Não foi possível carregar <code>data/oportunidades.json</code>. ' +
      escapeHtml(erro && erro.message ? erro.message : "Tente recarregar a página.") +
      "</div>";
  }

  global.NICAP = {
    CONFIG: CONFIG,
    CREDITO_RODAPE: CREDITO_RODAPE,
    slugify: slugify,
    tagSegmento: tagSegmento,
    tagCampus: tagCampus,
    parsePrazo: parsePrazo,
    classificarPrazo: classificarPrazo,
    gruposFonte: gruposFonte,
    pertenceAoGrupo: pertenceAoGrupo,
    origemDe: origemDe,
    blocosDe: function (valor) {
      return String(valor || "")
        .split(",")
        .map(function (s) { return s.trim(); })
        .filter(Boolean);
    },
    rotuloIdioma: function (codigo) {
      var mapa = {
        pt: "Português",
        en: "Inglês",
        es: "Espanhol",
        fr: "Francês",
        de: "Alemão",
      };
      return String(codigo || "")
        .split("/")
        .map(function (p) { return mapa[p] || p; })
        .join(" / ");
    },
    blocosTematicos: function (meta) {
      var lista = [{ bloco: "t2u", nome: "Portais prioritários (fontes gerais)" }];
      (meta && meta.blocos_tematicos ? meta.blocos_tematicos : []).forEach(function (b) {
        lista.push(b);
      });
      return lista;
    },
    formatarDataISO: formatarDataISO,
    formatarDataCurta: formatarDataCurta,
    urlSite: urlSite,
    htmlCalendario: htmlCalendario,
    urlGoogleAgendaEvento: urlGoogleAgendaEvento,
    htmlBotaoGoogleAgenda: htmlBotaoGoogleAgenda,
    campusTexto: campusTexto,
    statusVerificacao: statusVerificacao,
    escapeHtml: escapeHtml,
    ordenarPorPrazo: ordenarPorPrazo,
    carregarDados: carregarDados,
    filtrar: filtrar,
    cartaoOportunidade: cartaoOportunidade,
    abrirDetalhe: abrirDetalhe,
    iniciarLayout: iniciarLayout,
    mostrarErro: mostrarErro,
  };
})(window);
