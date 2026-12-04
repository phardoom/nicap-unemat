(function () {
  var root = document.getElementById("conteudo");
  var FORM_ALT = (window.NICAP_CONFIG || {}).LISTMONK_FORM_URL ||
    "https://nicap.srv1910845.hstgr.cloud/subscription/form";

  function uuidGeral(listas) {
    var item = listas.find(function (l) { return l.tipo === "geral"; });
    return item ? item.uuid : "";
  }

  function uuidSegmento(listas, numero) {
    var re = new RegExp("^Segmento 0?" + numero + "\\b");
    var item = listas.find(function (l) { return l.tipo === "segmento" && re.test(l.name); });
    return item ? item.uuid : "";
  }

  function uuidCampus(listas, nome) {
    var item = listas.find(function (l) {
      return l.tipo === "campus" && l.name.replace(/^Câmpus\s*[–-]\s*/, "") === nome;
    });
    return item ? item.uuid : "";
  }

  function checkboxes(prefix, itens, uuidFn, labelFn) {
    return itens.map(function (item, i) {
      var id = prefix + "-" + i;
      var uuid = uuidFn(item);
      if (!uuid) return "";
      return (
        '<label for="' + id + '">' +
          '<input type="checkbox" id="' + id + '" data-uuid="' + NICAP.escapeHtml(uuid) + '"> ' +
          NICAP.escapeHtml(labelFn(item)) +
        "</label>"
      );
    }).join("");
  }

  function montarPayload(email, nome, listas, uuidsMarcadas) {
    var geral = uuidGeral(listas);
    var uuids = [];
    [geral].concat(uuidsMarcadas).forEach(function (uuid) {
      if (uuid && uuids.indexOf(uuid) === -1) uuids.push(uuid);
    });
    var payload = { email: email, list_uuids: uuids };
    if (nome) payload.name = nome;
    return payload;
  }

  function mensagemErroSmtp() {
    return (
      "Não foi possível concluir a inscrição por aqui. O cadastro pode ter sido gravado, " +
      "mas o e-mail de confirmação ainda não sai (o SMTP do listmonk está em configuração). " +
      "Use o formulário do listmonk: <a href=\"" + NICAP.escapeHtml(FORM_ALT) +
      "\" rel=\"noopener noreferrer\" target=\"_blank\">" + NICAP.escapeHtml(FORM_ALT) + "</a>."
    );
  }

  function mostrarStatus(el, tipo, html) {
    el.hidden = false;
    el.className = "aviso aviso-" + tipo;
    el.innerHTML = html;
    el.focus();
  }

  Promise.all([
    NICAP.carregarDados(),
    fetch(NICAP.CONFIG.LISTAS_URL || "data/listmonk-lists.json", { cache: "no-cache" }).then(function (res) {
      if (!res.ok) throw new Error("Não foi possível carregar as listas da newsletter.");
      return res.json();
    }),
  ])
    .then(function (par) {
      var dados = par[0];
      var docListas = par[1];
      var listas = docListas.listas || [];
      NICAP.iniciarLayout(dados);

      document.getElementById("tags-segmentos").innerHTML = checkboxes(
        "seg",
        dados.metadados.segmentos,
        function (s) { return uuidSegmento(listas, s.numero); },
        function (s) { return s.nome; }
      );
      document.getElementById("tags-campus").innerHTML = checkboxes(
        "cam",
        dados.metadados.campus,
        function (c) { return uuidCampus(listas, c.nome); },
        function (c) { return c.nome; }
      );

      var form = document.getElementById("form-newsletter");
      var status = document.getElementById("status-newsletter");
      var botao = form.querySelector('button[type="submit"]');

      var emailEl = document.getElementById("email");
      emailEl.addEventListener("invalid", function () {
        this.setCustomValidity("Informe um e-mail válido.");
      });
      emailEl.addEventListener("input", function () {
        this.setCustomValidity("");
      });

      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var email = (document.getElementById("email").value || "").trim();
        var nome = (document.getElementById("nome").value || "").trim();
        if (!email) {
          mostrarStatus(status, "alerta", "Informe um e-mail válido.");
          return;
        }
        var marcadas = [];
        form.querySelectorAll("input[type=checkbox][data-uuid]:checked").forEach(function (box) {
          marcadas.push(box.getAttribute("data-uuid"));
        });
        var payload = montarPayload(email, nome, listas, marcadas);
        if (!payload.list_uuids.length) {
          mostrarStatus(status, "erro", "As listas da newsletter não carregaram. Tente de novo ou use o formulário do listmonk.");
          return;
        }
        if (botao) botao.disabled = true;
        mostrarStatus(status, "info", "Enviando inscrição…");
        fetch(NICAP.CONFIG.LISTMONK_SUBSCRIBE_URL, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        })
          .then(function (res) {
            if (res.ok) {
              mostrarStatus(
                status,
                "ok",
                "Inscrição recebida. Confirme pelo e-mail que enviamos (opt-in duplo). Sem essa confirmação você não entra na lista."
              );
              form.reset();
              return;
            }
            mostrarStatus(status, "alerta", mensagemErroSmtp());
          })
          .catch(function () {
            mostrarStatus(status, "alerta", mensagemErroSmtp());
          })
          .then(function () {
            if (botao) botao.disabled = false;
          });
      });
    })
    .catch(function (erro) {
      NICAP.iniciarLayout();
      NICAP.mostrarErro(root, erro);
    });
})();
