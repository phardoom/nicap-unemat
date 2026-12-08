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

  function svgIcone(nome) {
    var paths = {
      link: '<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M10 13a5 5 0 0 0 7.07 0l1.41-1.41a5 5 0 0 0-7.07-7.07L10 5.93"/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M14 11a5 5 0 0 0-7.07 0L5.52 12.41a5 5 0 1 0 7.07 7.07L14 18.07"/>',
      calendar: '<rect x="3" y="5" width="18" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path fill="none" stroke="currentColor" stroke-width="2" d="M16 3v4M8 3v4M3 11h18"/>',
      detalhe: '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M12 11v6M12 8h.01"/>',
      search: '<circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M20 20l-3.2-3.2"/>',
      chevron: '<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M6 9l6 6 6-6"/>',
      download: '<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 4v12m0 0l-4-4m4 4l4-4M5 20h14"/>',
    };
    return '<svg class="icone" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">' +
      (paths[nome] || "") + "</svg>";
  }

  function rotuloTema(escuro) {
    return escuro ? "Ativar tema claro" : "Ativar tema escuro";
  }

  function htmlIconeTema() {
    return (
      '<svg class="sun-and-moon" aria-hidden="true" width="24" height="24" viewBox="0 0 24 24">' +
        '<mask class="moon" id="mascara-lua-tema">' +
          '<rect x="0" y="0" width="100%" height="100%" fill="white"></rect>' +
          '<circle cx="24" cy="10" r="6" fill="black"></circle>' +
        "</mask>" +
        '<circle class="sun" cx="12" cy="12" r="6" mask="url(#mascara-lua-tema)" fill="currentColor"></circle>' +
        '<g class="sun-beams" stroke="currentColor">' +
          '<line x1="12" y1="1" x2="12" y2="3"></line>' +
          '<line x1="12" y1="21" x2="12" y2="23"></line>' +
          '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>' +
          '<line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>' +
          '<line x1="1" y1="12" x2="3" y2="12"></line>' +
          '<line x1="21" y1="12" x2="23" y2="12"></line>' +
          '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>' +
          '<line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>' +
        "</g>" +
      "</svg>"
    );
  }

  function sincronizarBotaoTema(btn, escuro) {
    if (!btn) return;
    var rotulo = rotuloTema(escuro);
    btn.setAttribute("aria-pressed", escuro ? "true" : "false");
    btn.setAttribute("aria-label", rotulo);
    btn.setAttribute("title", rotulo);
  }

  function htmlCalendario(relPath) {
    var rel = String(relPath || "calendarios/prazos.ics").replace(/^\/+/, "");
    var ics = SITE_URL + "/" + rel;
    var webcal = ics.replace(/^https:/, "webcal:");
    var gcal = "https://calendar.google.com/calendar/r?cid=" + encodeURIComponent(webcal);
    return (
      '<aside class="calendario-cta" aria-label="Assinar calendário de prazos">' +
        '<div class="cta-row">' +
          '<a class="btn btn-primary" href="' + escapeHtml(webcal) + '">' + svgIcone("calendar") + "Assinar no calendário</a>" +
          '<a class="btn btn-secondary" href="' + escapeHtml(gcal) + '" rel="noopener noreferrer" target="_blank">' +
            svgIcone("calendar") + "Assinar no Google Agenda</a>" +
          '<a class="btn btn-ghost" href="' + escapeHtml(urlSite(rel)) + '">' + svgIcone("download") + "Baixar .ics</a>" +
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

  function escapeIcs(texto) {
    return String(texto || "")
      .replace(/\\/g, "\\\\")
      .replace(/;/g, "\\;")
      .replace(/,/g, "\\,")
      .replace(/\r\n|\n|\r/g, "\\n");
  }

  function icsEventoUnico(op) {
    var datas = datasGoogleAgenda(op && op.prazo);
    if (!datas) return null;
    var partes = datas.dates.split("/");
    var inicio = partes[0];
    var fim = partes[1];
    var uid = ((op && op.id) || "nicap") + "@nicap.unemat.br";
    var stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
    var linhas;
    if (datas.timed) {
      linhas = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//NICAP UNEMAT//Radar de prazos//PT",
        "BEGIN:VEVENT",
        "UID:" + uid,
        "DTSTAMP:" + stamp,
        "DTSTART;TZID=America/Cuiaba:" + inicio,
        "DTEND;TZID=America/Cuiaba:" + fim,
        "SUMMARY:" + escapeIcs("Prazo: " + ((op && op.titulo) || "NICAP")),
        "DESCRIPTION:" + escapeIcs(detalhesGoogleAgenda(op)),
        "URL:" + ((op && (op.link_oficial || op.link_edital_pdf)) || SITE_URL),
        "END:VEVENT",
        "END:VCALENDAR",
      ];
    } else {
      linhas = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//NICAP UNEMAT//Radar de prazos//PT",
        "BEGIN:VEVENT",
        "UID:" + uid,
        "DTSTAMP:" + stamp,
        "DTSTART;VALUE=DATE:" + inicio,
        "DTEND;VALUE=DATE:" + fim,
        "SUMMARY:" + escapeIcs("Prazo: " + ((op && op.titulo) || "NICAP")),
        "DESCRIPTION:" + escapeIcs(detalhesGoogleAgenda(op)),
        "URL:" + ((op && (op.link_oficial || op.link_edital_pdf)) || SITE_URL),
        "END:VEVENT",
        "END:VCALENDAR",
      ];
    }
    return linhas.join("\r\n") + "\r\n";
  }

  function baixarIcsOportunidade(op) {
    var corpo = icsEventoUnico(op);
    if (!corpo) return;
    var blob = new Blob([corpo], { type: "text/calendar;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = ((op && op.id) || "prazo-nicap") + ".ics";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  function htmlBotaoGoogleAgenda(op) {
    var url = urlGoogleAgendaEvento(op);
    if (!url) {
      return '<button type="button" class="btn btn-secondary" disabled title="prazo a confirmar" aria-label="Adicionar ao Google Agenda (prazo a confirmar)">' +
        svgIcone("calendar") + "Adicionar ao Google Agenda</button>";
    }
    return '<a class="btn btn-secondary" href="' + escapeHtml(url) + '" rel="noopener noreferrer" target="_blank">' +
      svgIcone("calendar") + "Adicionar ao Google Agenda</a>";
  }

  function htmlAcoesAgenda(op) {
    var google = htmlBotaoGoogleAgenda(op);
    var url = urlGoogleAgendaEvento(op);
    if (!url) return '<div class="acoes-agenda">' + google + "</div>";
    return (
      '<div class="acoes-agenda">' +
        google +
        '<details class="menu-agenda">' +
          '<summary aria-label="Mais ações de agenda">' + svgIcone("chevron") + "</summary>" +
          '<div class="menu-agenda-lista" role="menu">' +
            '<a role="menuitem" href="' + escapeHtml(url) + '" rel="noopener noreferrer" target="_blank">' +
              svgIcone("calendar") + "Abrir no Google Agenda</a>" +
            '<button type="button" role="menuitem" data-ics="' + escapeHtml(op.id) + '">' +
              svgIcone("download") + "Baixar .ics deste prazo</button>" +
          "</div>" +
        "</details>" +
      "</div>"
    );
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

  function textoFaltam(prazoInfo) {
    if (!prazoInfo || prazoInfo.dias === null || prazoInfo.dias === undefined) return "";
    if (prazoInfo.encerrado) return "";
    if (prazoInfo.dias === 0) return "Faltam 0 dias";
    if (prazoInfo.dias === 1) return "Falta 1 dia";
    return "Faltam " + prazoInfo.dias + " dias";
  }

  function htmlPrazoDestaque(op, prazo) {
    var dataCurta = formatarDataCurta(op && op.prazo) || (op && op.prazo_texto ? String(op.prazo_texto).slice(0, 32) : "sem data");
    var faltam = textoFaltam(prazo);
    return (
      '<div class="card-prazo-destaque">' +
        '<span class="badge badge-' + prazo.chave + '">' + escapeHtml(prazo.rotulo) + "</span>" +
        "<strong>Prazo: " + escapeHtml(dataCurta) + "</strong>" +
        (faltam ? '<span class="contagem-prazo">' + escapeHtml(faltam) + "</span>" : "") +
      "</div>"
    );
  }

  function htmlPrazoTexto(op, completo) {
    var texto = (op && op.prazo_texto) || "não informado";
    var longo = String(texto).length > 110;
    if (completo || !longo) {
      return '<p class="card-prazo-texto">' + escapeHtml(texto) + "</p>";
    }
    return (
      '<p class="card-prazo-texto is-clamp">' + escapeHtml(texto) + "</p>" +
      '<button type="button" class="btn-ver-mais" data-ver-mais>ver mais</button>'
    );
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

  function htmlBadgesTopo(op, prazo, agora) {
    var verif = statusVerificacao(op);
    var origem = origemDe(op);
    var prioridade = op.prioridade ? '<span class="badge badge-prio">' + escapeHtml(op.prioridade) + "</span>" : "";
    return (
      '<span class="badge badge-' + origem.chave + '">' + escapeHtml(origem.rotulo) + "</span>" +
      '<span class="badge badge-' + verif.chave + '">' + escapeHtml(verif.rotulo) + "</span>" +
      htmlBadgeProrrogado(op) +
      prioridade +
      htmlSeloVerificado(op, agora)
    );
  }

  function cartaoOportunidade(op, agora, opcoes) {
    opcoes = opcoes || {};
    agora = agora || new Date();
    var prazo = classificarPrazo(op.prazo, agora, op);
    var verif = statusVerificacao(op);
    var classes = ["card", "card-op"];
    if (prazo.urgente) classes.push("is-urgente");
    if (prazo.encerrado) classes.push("is-encerrado");
    if (verif.chave === "a_confirmar") classes.push("is-confirmar");
    var compacto = opcoes.compacto || opcoes.faixa;
    var corpoExtra = compacto
      ? ""
      : '<p class="card-resumo">' + escapeHtml(op.resumo || "") + "</p>" +
        '<p class="meta-line"><strong>Papel da UNEMAT:</strong> ' + escapeHtml(op.elegibilidade || "—") + "</p>" +
        '<p class="meta-line"><strong>Câmpus:</strong> ' + escapeHtml(campusTexto(op.campus)) + "</p>";
    return (
      '<article class="' + classes.join(" ") + '" id="' + escapeHtml(op.id) + '" data-id="' + escapeHtml(op.id) + '">' +
        '<p class="card-org">' + escapeHtml(op.orgao || "") + "</p>" +
        '<div class="card-top">' + htmlBadgesTopo(op, prazo, agora) + "</div>" +
        "<h3>" + escapeHtml(op.titulo) + "</h3>" +
        htmlPrazoDestaque(op, prazo) +
        '<p class="card-valor"><strong>Valor:</strong> ' + escapeHtml(op.valor_texto || "não publicado neste radar") + "</p>" +
        htmlPrazoTexto(op, false) +
        '<div class="chip-row">' + chipsSegmentos(op.segmentos) + "</div>" +
        corpoExtra +
        '<div class="card-actions">' +
          '<button type="button" class="btn btn-ghost" data-detalhe="' + escapeHtml(op.id) + '">' +
            svgIcone("detalhe") + "Ver detalhe</button>" +
          '<a class="btn btn-primary" href="' + escapeHtml(op.link_oficial) + '" rel="noopener noreferrer" target="_blank">' +
            svgIcone("link") + "Link oficial</a>" +
          htmlAcoesAgenda(op) +
          (opcoes.verRadar ? '<a class="btn btn-ghost" href="' + urlSite("radar.html#" + encodeURIComponent(op.id)) + '">Ver no radar</a>' : "") +
        "</div>" +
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
        htmlPrazoDestaque(op, prazo) +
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
        '<div class="card-actions">' +
          '<a class="btn btn-primary" href="' + escapeHtml(pdf) + '" rel="noopener noreferrer" target="_blank">' +
            svgIcone("link") + "Abrir edital (PDF)</a>" +
          '<a class="btn btn-ghost" href="' + escapeHtml(op.link_oficial) + '" rel="noopener noreferrer" target="_blank">' +
            svgIcone("link") + "Página oficial</a>" +
          htmlAcoesAgenda(op) +
          '<a class="btn btn-ghost" href="' + urlSite("radar.html#" + encodeURIComponent(op.id)) + '">Abrir no radar</a>' +
        "</div>" +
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
    return [
      { href: urlSite("index.html"), id: "inicio", label: "Início" },
      { href: urlSite("radar.html"), id: "oportunidades", label: "Oportunidades" },
      { href: urlSite("index.html#calendario-cta"), id: "prazos", label: "Prazos/Agenda" },
      { href: urlSite("campus.html"), id: "campus", label: "Câmpus" },
      { href: urlSite("segmentos.html"), id: "segmentos", label: "Segmentos" },
      { href: urlSite("fontes.html"), id: "fontes", label: "Fontes" },
      { href: urlSite("sobre.html"), id: "sobre", label: "Sobre" },
    ];
  }

  function paginaAtual() {
    var path = (location.pathname || "").toLowerCase();
    var hash = (location.hash || "").toLowerCase();
    if (path.indexOf("/campus/") !== -1) return "campus";
    if (path.indexOf("/segmento/") !== -1) return "segmentos";
    var file = (path.split("/").pop() || "index.html");
    if (!file || file === "") file = "index.html";
    if (file === "index.html" || file === "/") {
      if (hash === "#calendario-cta") return "prazos";
      return "inicio";
    }
    if (file === "radar.html") return "oportunidades";
    return file.replace(".html", "");
  }

  function htmlMigalha(itens) {
    itens = itens || [];
    if (!itens.length) return "";
    var lis = itens.map(function (item, i) {
      var ultimo = i === itens.length - 1;
      if (ultimo || !item.href) {
        return '<li aria-current="page">' + escapeHtml(item.label) + "</li>";
      }
      return "<li><a href=\"" + escapeHtml(item.href) + "\">" + escapeHtml(item.label) + "</a></li>";
    }).join("");
    return '<nav aria-label="Migalha de pão"><ol class="migalha">' + lis + "</ol></nav>";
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
    var rotuloTemaBtn = rotuloTema(temaEscuro);
    var telegram = CONFIG.TELEGRAM_URL || "https://t.me/NicapUnemat_bot";
    return (
      '<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>' +
      '<header class="site-header">' +
        '<div class="flag-bar" aria-hidden="true"></div>' +
        '<div class="gov-bar">' +
          '<div class="gov-bar-inner">' +
            "<span>Universidade do Estado de Mato Grosso</span>" +
            '<a href="' + escapeHtml(telegram) + '" rel="noopener noreferrer" target="_blank">Telegram @NicapUnemat_bot</a>' +
          "</div>" +
        "</div>" +
        '<div class="header-inner">' +
          '<a class="brand" href="' + urlSite("index.html") + '">' +
            '<img class="brand-brasao" src="' + urlSite("assets/brasao-unemat.png") + '" width="48" height="52" alt="Brasão da Universidade do Estado de Mato Grosso">' +
            '<span class="brand-text">' +
              "<strong>NICAP</strong>" +
              "<small>Núcleo de Inteligência e Captação de Recursos · UNEMAT</small>" +
            "</span>" +
          "</a>" +
          '<form class="busca-site" role="search" action="' + urlSite("radar.html") + '" method="get">' +
            '<input type="search" name="q" placeholder="Buscar oportunidades" aria-label="Buscar oportunidades" autocomplete="off">' +
            '<button type="submit" aria-label="Buscar">' + svgIcone("search") + "</button>" +
          "</form>" +
          '<div class="header-actions">' +
            '<button class="tema-toggle" id="alternar-tema" type="button" aria-live="polite" aria-pressed="' +
              (temaEscuro ? "true" : "false") + '" aria-label="' + rotuloTemaBtn + '" title="' + rotuloTemaBtn + '">' +
              htmlIconeTema() +
            "</button>" +
            '<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="menu-principal">Menu</button>' +
          "</div>" +
        "</div>" +
        '<div class="nav-wrap" id="menu-principal">' +
          '<nav class="site-nav" aria-label="Principal">' + links + "</nav>" +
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
          '<div class="footer-colunas">' +
            '<div class="footer-marca">' +
              '<img src="' + urlSite("assets/brasao-unemat.png") + '" width="48" height="52" alt="">' +
              "<div>" +
                "<h2>NICAP / UNEMAT</h2>" +
                "<p>Núcleo de Inteligência e Captação de Recursos da Universidade do Estado de Mato Grosso. Conteúdo em português do Brasil. Atualização do radar: " +
                escapeHtml(data) + ".</p>" +
              "</div>" +
            "</div>" +
            "<div>" +
              "<h2>Navegação</h2>" +
              "<ul>" +
                '<li><a href="' + urlSite("index.html") + '">Início</a></li>' +
                '<li><a href="' + urlSite("radar.html") + '">Oportunidades</a></li>' +
                '<li><a href="' + urlSite("campus.html") + '">Câmpus</a></li>' +
                '<li><a href="' + urlSite("segmentos.html") + '">Segmentos</a></li>' +
                '<li><a href="' + urlSite("fontes.html") + '">Fontes</a></li>' +
                '<li><a href="' + urlSite("sobre.html") + '">Sobre</a></li>' +
              "</ul>" +
            "</div>" +
            "<div>" +
              "<h2>Canais</h2>" +
              "<ul>" +
                '<li><a href="' + escapeHtml(telegram) + '" rel="noopener noreferrer" target="_blank">Telegram @NicapUnemat_bot</a></li>' +
                '<li><a href="https://www.unemat.br/" rel="noopener noreferrer" target="_blank">unemat.br</a></li>' +
                '<li><a href="' + urlSite("index.html#calendario-cta") + '">Calendário de prazos</a></li>' +
              "</ul>" +
            "</div>" +
          "</div>" +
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
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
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
    sincronizarBotaoTema(document.querySelector(".tema-toggle"), tema === "escuro");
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
      var verMais = e.target.closest("[data-ver-mais]");
      if (verMais) {
        var card = verMais.closest(".card-op");
        if (card) {
          var texto = card.querySelector(".card-prazo-texto");
          if (texto) texto.classList.remove("is-clamp");
        }
        verMais.remove();
        return;
      }
      var icsBtn = e.target.closest("[data-ics]");
      if (icsBtn) {
        var icsId = icsBtn.getAttribute("data-ics");
        var listaIcs = (dadosLayout && dadosLayout.oportunidades) || [];
        var opIcs = listaIcs.filter(function (item) { return item.id === icsId; })[0];
        if (opIcs) baixarIcsOportunidade(opIcs);
        return;
      }
      var btn = e.target.closest("[data-detalhe]");
      if (!btn) return;
      var id = btn.getAttribute("data-detalhe");
      var lista = (dadosLayout && dadosLayout.oportunidades) || [];
      var op = lista.filter(function (item) { return item.id === id; })[0];
      if (op) abrirDetalhe(op);
    });
    document.addEventListener("click", function (e) {
      if (e.target.closest(".menu-agenda")) return;
      document.querySelectorAll(".menu-agenda[open]").forEach(function (el) {
        el.removeAttribute("open");
      });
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
    htmlAcoesAgenda: htmlAcoesAgenda,
    htmlMigalha: htmlMigalha,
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
