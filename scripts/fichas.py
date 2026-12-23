"""Aplica a ficha padronizada às oportunidades abertas, sem inventar valores."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DADOS = ROOT / "data" / "oportunidades.json"
NI = "não informado no edital"
HOJE = "2026-12-05"


def vp(texto: str, numero: float | int | None = None, moeda: str | None = None) -> dict[str, Any]:
    return {"texto": texto, "numero": numero, "moeda": moeda}


def ct(status: str, detalhe: str = NI) -> dict[str, str]:
    if status not in ("exige", "exigida", "não exige", "não exigida", "não informado"):
        raise ValueError(status)
    return {"status": status, "detalhe": detalhe}


def et(*pares: tuple[str, str | None]) -> list[dict[str, Any]]:
    return [{"nome": nome, "data": data} for nome, data in pares]


FICHAS: dict[str, dict[str, Any]] = {
    "almt-emendas-ploa-2027": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Não é edital: a indicação é feita por deputado estadual na LOA 2027. A UNEMAT depende de articulação política com os gabinetes (Reitoria / NICAP).",
        "link_edital_pdf": "https://mtagora.com.br/noticia/192392/almt-publica-calendario-de-tramitacao-da-loa-2027-com-audiencias-publicas-e-prazo-para-emendas",
        "etapas": et(
            ("Prazo para emendas à PLOA 2027", "2026-12-07"),
            ("Audiência pública da CFAEO sobre a LOA 2027 (agenda oficial da ALMT)", "2026-12-10"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-petrobras-31-2026-inspiracao": {
        "valor_por_proposta": vp(
            "não informado no edital (orçamento global R$ 30,24 milhões em bolsas ATP-B, três ciclos de 36 meses)"
        ),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A instituição, via Pró-Reitor(a) de Extensão ou pessoa indicada por ofício (Anexo II da chamada).",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-31-2026/chamadapublica31_2026_CNPq_Petrobras_projetoinspirAO_2825317.pdf",
        "etapas": et(
            ("Submissão da proposta", "2026-12-08"),
            ("Julgamento (janeiro de 2027)", None),
            ("Resultado final (fevereiro de 2027)", None),
            ("Implementação (março de 2027)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "finep-cooperamais-tecnologia-ict": {
        "valor_por_proposta": vp(
            "R$ 3.000.000,00 a R$ 15.000.000,00 por proposta (orçamento total de R$ 100 milhões do FNDCT/CT-Agro)",
            None,
            "BRL",
        ),
        "contrapartida": ct(
            "exigida",
            "Convenente estadual deve prever contrapartida financeira de 0,1% a 10% nas áreas SUDECO/PNDR (Mato Grosso) ou 2% a 20% nas demais (item 8.3 do edital, 3ª Rerratificação); pessoal e encargos dos pesquisadores da proposta contam como contrapartida.",
        ),
        "proponente_unemat": "ICT pública (UNEMAT) como Executora Principal; só uma proposta por ICT Executora Principal, que pode ser coexecutora de outras. Exige parceria formal prévia de 1 ano com cooperativa da agricultura familiar com CAF ativo.",
        "link_edital_pdf": "https://www.finep.gov.br/documents/20120/758476/Edital+da+CHAMADA+P%C3%9ABLICA+COOPERAMAIS_ICT+%283a.+Rerratifica%C3%A7%C3%A3o%29.pdf/6e8932f4-1dd1-c8ac-923b-acf4a8bd8030?version=1.0&t=1796848115879&download=true&objectDefinitionExternalReferenceCode=5c06f88d-cc8a-003f-94e4-d9ed8cb642f3&objectEntryExternalReferenceCode=210abaf6-4a7f-ff17-465b-95f6d4fd2f3e",
        "etapas": et(
            ("Envio da proposta na plataforma da Finep (prorrogado; prazo anterior 08/12/2026)", "2026-12-11"),
            ("Resultado preliminar da habilitação", "2027-01-22"),
            ("Resultado final da habilitação (a partir de)", "2027-03-03"),
            ("Resultado preliminar da avaliação de mérito", "2027-05-12"),
            ("Resultado final da avaliação de mérito", "2027-06-23"),
        ),
        "prorrogado": True,
        "prazo_original": "2026-12-08T18:00:00-03:00",
        "prazo": "2026-12-11T17:00:00-03:00",
    },
    "desafios-da-amazonia-propostas-finais": {
        "valor_por_proposta": vp(
            "R$ 6 milhões a R$ 8 milhões do Fundo Amazônia por projeto (até R$ 10 milhões com FAPs)",
            6000000,
            "BRL",
        ),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Redes de ICT da Amazônia Legal aprovadas na fase de pré-propostas; participação da UNEMAT a confirmar (só quem passou em 13/10/2026).",
        "link_edital_pdf": "https://www.amazoniamaisdez.org.br/chamadas-abertas",
        "etapas": et(
            ("Pré-propostas (encerrado)", "2026-09-01"),
            ("Resultado das pré-propostas", "2026-10-13"),
            ("Propostas finais", "2026-12-08"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "energisa-mt-cpp-001-2026": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT como unidade consumidora / cliente da concessão da Energisa MT; regras específicas a confirmar no edital em PDF.",
        "link_edital_pdf": "https://www.energisa.com.br/noticias/sustentabilidade/grupo-energisa-abre-chamada-publica-para-selecao-de-projetos-de",
        "etapas": et(("Envio de projetos", "2026-12-09")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-capes-30-2026-mai-dai": {
        "valor_por_proposta": vp("não informado no edital (orçamento global R$ 62,44 milhões)"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A ICT (UNEMAT) submete por Representante Institucional (pró-reitor de pesquisa ou pós-graduação). Linha 1 exige histórico de parcerias com empresas ou governo.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-30-2026/chamada-publica-cnpq-N-30-2026",
        "etapas": et(("Submissão da proposta", "2026-12-11")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "capes-20-2026-apcn": {
        "valor_por_proposta": vp("Sem recurso direto (autoriza novos mestrados e doutorados)"),
        "contrapartida": ct("não exige", "O edital autoriza cursos novos; não prevê financiamento nem contrapartida financeira."),
        "proponente_unemat": "A instituição, via coordenador(a) do curso proposto na Plataforma Sucupira, com PDI e regimentos.",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/edital_2931284_sei_2930362_edital_20_2026___alteracao-1.pdf/@@display-file/file",
        "etapas": et(
            ("Cadastro ou atualização cadastral da IES", "2027-01-18"),
            ("Submissão de propostas de cursos novos", "2027-02-17"),
            ("Análise documental e de mérito (a partir de março de 2027)", None),
            ("Divulgação dos resultados (a partir do 2º semestre de 2027)", None),
        ),
        "prorrogado": True,
        "prazo_original": "2026-12-18T18:00:00-03:00",
        "prazo": "2027-02-17T18:00:00-03:00",
        "prazo_texto": "17/02/2027, 18h (horário de Brasília) = 17h em Cuiabá",
    },
    "capes-11-2026-catedra-jorge-amado": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Pesquisador(a) individual (cátedra, pós-doutorado, doutorado-sanduíche); a UNEMAT precisa estar cadastrada no Sistema de Inscrições da CAPES.",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/23042026_Edital_2806958_SEI_2806040_Edital_11_2026.pdf/@@display-file/file",
        "etapas": et(
            ("Cadastro de instituição no Sistema de Inscrições da CAPES", "2026-12-21"),
            ("Dúvidas e questionamentos", "2026-12-28"),
            ("Inscrição das propostas", "2026-12-30"),
            ("Divulgação do resultado final (até 30 de junho de 2027)", "2027-06-30"),
            ("Início das atividades (a partir de setembro de 2027)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "transferegov-56585-ms-telessaude": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Propostas pelo InvestSUS, com emenda parlamentar. Enquadramento da UNEMAT: não informado no edital / a confirmar no Transferegov.",
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=56585",
        "etapas": et(("Janela para propostas com emenda", "2026-12-30")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "transferegov-56580-ms-pdi-saude-emenda": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": (
            "Proposta cadastrada no Portal do Fundo Nacional de Saúde, com indicação de emenda parlamentar. "
            "Enquadramento da UNEMAT (fundação pública estadual): a confirmar no Transferegov / Fundo Nacional de Saúde."
        ),
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=56580",
        "etapas": et(
            ("Início da janela para propostas com emenda", "2026-05-19"),
            ("Fim da janela para propostas com emenda", "2026-12-31"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "transferegov-55942-mec-fnde-ies-nao-federais": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A instituição via Reitoria, como Administração Pública Estadual, com emenda indicada no Transferegov. Enquadramento da UNEMAT: a confirmar.",
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=55942",
        "etapas": et(("Janela para propostas com emenda", "2026-12-31")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "transferegov-56088-mapa-agropecuario": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Exige emenda de comissão já indicada em favor do proponente. Aderência da UNEMAT: não informado no edital / baixa, a confirmar.",
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=56088",
        "etapas": et(("Janela para propostas com emenda de comissão", "2026-12-31")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-33-2026-bolsas-produtividade": {
        "valor_por_proposta": vp("Bolsa de produtividade em pesquisa (valores da tabela vigente do CNPq; não lidos neste ciclo)"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Docente/pesquisador(a) individual com vínculo à UNEMAT, nas modalidades PQ e demais linhas da Chamada 33/2026.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-33-2026/chamada-publica-cnpq-N-33-2026",
        "etapas": et(("Submissão da proposta", "2027-01-07")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "finep-proninc-2026": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A instituição (ICT) no SISGON; cadastro institucional e envio da proposta pela UNEMAT / fundação de apoio, nos termos do edital.",
        "link_edital_pdf": "https://www.finep.gov.br/l/1057230",
        "etapas": et(
            ("Cadastro SISGON", "2026-11-17"),
            ("Envio da proposta", "2027-01-14"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "erasmus-plus-2027-cbhe": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT entra como parceira de país terceiro num consórcio liderado por instituição europeia (Capacity Building in Higher Education). Quem submete é o coordenador europeu no Funding & Tenders.",
        "link_edital_pdf": "https://eur-lex.europa.eu/eli/C/2026/6148/oj/eng",
        "etapas": et(("Submissão (17h, horário de Bruxelas)", "2027-02-09")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-27-2026-ct-hidro-vulnerabilidades": {
        "valor_por_proposta": vp("R$ 2.000.000,00 a R$ 5.000.000,00 (itens 4.5 da Chamada)"),
        "contrapartida": ct(
            "não exige",
            "Não exige contrapartida financeira. Obras civis e despesas de rotina (luz, água, telefone) são contrapartida obrigatória da instituição de execução (item 5.5, alíneas b e e).",
        ),
        "proponente_unemat": "Docente doutor da UNEMAT como coordenador, com a UNEMAT como instituição de execução; a confirmar o cadastro da UNEMAT no Diretório de Instituições do CNPq. Precisa de 1 parceira de PD&I e 1 prefeitura ou consórcio municipal.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-27-2026/Chamada_27_2026___Vulnerabilidades.pdf",
        "etapas": [
            {"nome": "Lançamento da Chamada (DOU e página do CNPq)", "data": "2026-12-04"},
            {"nome": "Prazo para impugnação da Chamada", "data": "2026-12-14"},
            {"nome": "Data limite para submissão das propostas (18h30 de Brasília; prorrogado de 01/02/2027 pelo Cronograma Retificado)", "data": "2027-03-03"},
            {"nome": "Período de julgamento (antes 22 a 26/03/2027)", "data": "2027-04-26/2027-04-30"},
            {"nome": "Resultado preliminar (DOU e página do CNPq; antes 08/04/2027)", "data": "2027-05-13"},
            {"nome": "Prazo final para recurso administrativo (antes 19/04/2027)", "data": "2027-05-24"},
            {"nome": "Decisão final (DOU e página do CNPq; antes 25/05/2027)", "data": "2027-06-30"},
        ],
        "prorrogado": True,
        "prazo_original": "2027-02-01T18:30:00-03:00",
        "prazo": "2027-03-03T18:30:00-03:00",
    },
    "erasmus-plus-2027-jean-monnet-ensino-superior": {
        "valor_por_proposta": vp(
            "Máximo de € 35.000 (Module), € 60.000 (Chair) ou € 100.000 (Centre of Excellence), em montante fixo conforme tabela de país e horas do Guia"
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital (o Guia descreve financiamento por montante fixo, sem citar percentual de contrapartida)",
        ),
        "proponente_unemat": "A UNEMAT como candidata única, por meio de docente que ministre ou coordene a ação em estudos da União Europeia",
        "link_edital_pdf": "https://erasmus-plus.ec.europa.eu/sites/default/files/2026-11/programme-guide-erasmus-27_en.pdf",
        "etapas": et(("Submissão de propostas no portal Funding & Tenders (17h de Bruxelas)", "2027-02-03T17:00:00+01:00")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-22-2026-sinapir": {
        "valor_por_proposta": vp(
            "Até R$ 100.000,00 por projeto (R$ 80 mil em bolsas e R$ 20 mil em custeio); na Linha 9 (Observatório de Políticas Públicas para a Promoção da Igualdade Racial), até R$ 125.000,00 (R$ 105 mil em bolsas e R$ 20 mil em custeio) — itens 4.4 e 4.4.1 da Chamada",
            100000,
            "BRL",
        ),
        "contrapartida": ct(
            "não exige",
            "Não exige contrapartida financeira. Despesas de rotina (luz, água, telefone) e obras civis (salvo adaptações a equipamentos) são contrapartida obrigatória da instituição de execução (itens 5.4.b e 5.4.e).",
        ),
        "proponente_unemat": "Docente/pesquisador(a) da UNEMAT, pessoa física, com no mínimo mestrado, Lattes atualizado e vínculo formal com a UNEMAT, como coordenador; a UNEMAT entra como instituição de execução (ICT cadastrada no Diretório de Instituições do CNPq). Uma proposta por proponente, em qualquer das 9 linhas. Submissão na Plataforma Integrada Carlos Chagas.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-22-2026/Chamada_22_2026_e_Anexo_com_Linhas_Tematicas.pdf",
        "etapas": et(
            ("Lançamento da Chamada (DOU e página do CNPq)", "2026-12-14"),
            ("Prazo para impugnação da Chamada", "2026-12-28"),
            ("Data-limite para submissão das propostas (23h59 de Brasília)", "2027-02-15"),
            ("Período de julgamento", "2027-02-22/2027-02-26"),
            ("Resultado preliminar (DOU e página do CNPq)", "2027-03-05"),
            ("Prazo final para recurso administrativo", "2027-03-15"),
            ("Decisão final (DOU e página do CNPq)", "2027-03-22"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-15T23:59:00-03:00",
    },
    "cnpq-23-2026-lelia-gonzalez": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Docente/pesquisador(a) da UNEMAT nas condições da Chamada 23/2026 (Lélia Gonzalez); detalhes de titularidade não lidos além do que consta na página da chamada.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-23-2026/chamada-publica-cnpq-N-23-2026",
        "etapas": et(("Submissão da proposta", "2027-03-01")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-38-2026-feminicidio": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Docente/pesquisador(a) da UNEMAT nas condições da Chamada 38/2026; detalhes de titularidade não lidos além do que consta na página da chamada.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-38-2026/chamada-publica-cnpq-N-38-2026",
        "etapas": et(("Submissão da proposta", "2027-03-02")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "finep-pesquisa-clinica-sus": {
        "valor_por_proposta": vp(
            "Mínimo de R$ 5.000.000,00 por proposta; máximo conforme o grupo de município/UF no edital. Orçamento global R$ 120 milhões.",
            5000000,
            "BRL",
        ),
        "contrapartida": ct(
            "exige",
            "ICT estadual/municipal e entidades convenentes devem prever contrapartida financeira (faixas de 0,1% a 20% conforme vulnerabilidade e ente). Entidade federal: ver item de contrapartida do edital.",
        ),
        "proponente_unemat": "ICT pública estadual (UNEMAT) como proponente/convenente, podendo atuar com fundação de apoio credenciada. Cadastro em https://cadastro.finep.gov.br/.",
        "link_edital_pdf": "https://www.finep.gov.br/l/1171625",
        "etapas": et(
            ("Cadastro «Básico de Pessoa Jurídica» e documentos institucionais", "2027-01-15"),
            ("Envio da proposta (18h, horário de Brasília)", "2027-03-04"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "cnpq-anr-32-2026-brasil-franca": {
        "valor_por_proposta": vp("Até R$ 1,5 milhão de custeio por proposta (até 4 projetos)", 1500000, "BRL"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Coordenador(a) brasileiro(a) em ICT (UNEMAT), com grupo francês parceiro, nas áreas Saúde/Uma Só Saúde e Contínuo Digital.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-32-2026/chamada-publica-cnpq-N-32-2026",
        "etapas": et(("Submissão da proposta", "2027-03-31")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "msca-staff-exchanges-2027": {
        "valor_por_proposta": vp(
            "não informado no edital (orçamento indicativo geral da chamada: € 95,15 milhões)",
            None,
            "EUR",
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital. No ciclo 2026 organizações brasileiras dependiam de cofinanciamento das FAPs via CONFAP. Em 2027, a chamada do CONFAP de 15/12/2026 lista 11 FAPs participantes, sem a FAPEMAT (outras FAPs podem aderir depois).",
        ),
        "proponente_unemat": "A UNEMAT entra como organização parceira de um consórcio europeu; quem submete é o coordenador no portal Funding & Tenders.",
        "link_edital_pdf": "https://rea.ec.europa.eu/funding-and-grants/horizon-europe-marie-sklodowska-curie-actions/msca-staff-exchanges_en",
        "etapas": et(
            ("Abertura da chamada", "2026-12-15"),
            ("Prazo de submissão (17h, horário de Bruxelas)", "2027-04-13"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "iki-medium-grants-2026": {
        "valor_por_proposta": vp("€ 300.000 a € 800.000 por projeto", 300000, "EUR"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Proponente líder: OSC, instituição acadêmica ou entidade sem fins lucrativos sediada na Alemanha. A UNEMAT entra como parceira de implementação no Brasil.",
        "link_edital_pdf": "https://www.international-climate-initiative.com/en/find-funding/medium-grants/medium-grants-2026/",
        "etapas": et(("Envio do esboço (outline), 11h59 CET", "2027-01-12")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "iki-large-grants-2026": {
        "valor_por_proposta": vp("€ 7 milhões a € 15 milhões por projeto", 7000000, "EUR"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Consórcio liderado por organização internacional ou alemã; a UNEMAT atua como parceira técnico-científica.",
        "link_edital_pdf": "https://www.international-climate-initiative.com/en/find-funding/large-grants/large-grants-2026/",
        "etapas": et(("Envio de outlines, 14h CET", "2027-02-09")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "iki-small-grants-call8": {
        "valor_por_proposta": vp("€ 60.000 a € 200.000 por projeto (1 a 2 anos)", 60000, "EUR"),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT não se enquadra como proponente (OSC local com receita anual média entre € 60 mil e € 500 mil). Pode apoiar OSC parceira como parceira técnica.",
        "link_edital_pdf": "https://iki-small-grants.de/funding/",
        "etapas": et(
            ("Verificação de elegibilidade", "2027-01-08"),
            ("Convite às elegíveis", "2027-02-02"),
            ("Proposta completa", "2027-03-16"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "erasmus-plus-2027-ka171": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Quem submete é a universidade europeia com Carta Erasmus (ECHE). A UNEMAT participa como parceira de país terceiro, com acordo interinstitucional prévio.",
        "link_edital_pdf": "https://eur-lex.europa.eu/eli/C/2026/6148/oj/eng",
        "etapas": et(("Submissão pela universidade europeia (12h, horário de Bruxelas)", "2027-02-18")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "fundo-ecos-54-2026-urubu-branco": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT não é proponente; o edital é restrito a organizações da Terra Indígena Urubu Branco (MT). A universidade pode apoiar como parceira técnica ou em extensão.",
        "link_edital_pdf": "https://fundoecos.org.br/editais/",
        "etapas": et(("Inscrições (18h, horário de Brasília)", "2027-01-29")),
        "prorrogado": False,
        "prazo_original": None,
    },
    "daad-study-visits-artistas-arquitetos-2027": {
        "valor_por_proposta": vp(
            "Bolsa mensal de cerca de € 2.000 (assistentes/lecturers) ou € 2.150 (professores), mais auxílio de viagem; estadias de 1 a 3 meses",
            2000,
            "EUR",
        ),
        "contrapartida": ct("não exige", "Bolsa individual do DAAD; o anúncio não exige contrapartida da IES de origem."),
        "proponente_unemat": "Docente universitário(a) de arquitetura, artes, cinema, design, comunicação visual, artes cênicas, dança ou música, com anfitrião na Alemanha. Candidatura individual no portal do DAAD.",
        "link_edital_pdf": "https://www.daad-brasil.org/pt/2026/02/09/estadias-de-pesquisa-na-alemanha-para-professores-universitarios-de-artes-e-arquitetura/",
        "etapas": et(
            ("Candidatura (estadias a partir de setembro de 2027)", "2027-03-11"),
            ("Decisão de seleção (junho de 2027)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "capes-24-2026-pci-minter-dinter": {
        "valor_por_proposta": vp(
            "Sem recurso direto (a aprovação não implica apoio orçamentário para implantação, item 6.1 do edital)"
        ),
        "contrapartida": ct(
            "não exige",
            "O edital não prevê financiamento nem contrapartida financeira; com instituição pública envolvida, é obrigatório enviar os termos de ciência sobre gratuidade (Anexos II e III) e é vedada a cobrança de mensalidades ou taxas dos discentes.",
        ),
        "proponente_unemat": "Como receptora: coordenador(a) da UNEMAT (docente, pesquisador ou pós-doutor vinculado) e anuência institucional, com a proposta submetida pelo PPG promotor parceiro. Como promotora: coordenação de PPG da UNEMAT com nota mínima 4 (Minter) ou 5 (Dinter), com homologação da Pró-Reitoria de Pesquisa e Pós-Graduação (PRPPG).",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/edital_2878169_edital_24_2026___pci.pdf/@@display-file/file",
        "etapas": et(
            ("Cadastro de instituições na Plataforma Sucupira (até 18h de Brasília; prorrogado de 10/12/2026)", "2027-01-11"),
            ("Submissão dos projetos (de 14/09 até 18h de Brasília; prorrogado de 17/12/2026)", "2027-01-18"),
            ("Análise documental e de mérito (a partir de; antes 11/01/2027)", "2027-01-25"),
            ("Divulgação dos resultados (a partir de)", "2027-05-03"),
            ("Interposição de recursos (20 dias após o resultado)", None),
            ("Prazo para início da turma (24 meses após o resultado)", None),
        ),
        "prorrogado": True,
        "prazo_original": "2026-12-17T18:00:00-03:00",
        "prazo": "2027-01-18T18:00:00-03:00",
    },
    "serrapilheira-chamada-10-2026-ciencia": {
        "valor_por_proposta": vp(
            "Até R$ 500.000,00 por cientista em cinco anos, mais acesso a bônus de diversidade de até 30% do orçamento aprovado (fora da proposta)",
            500000,
            "BRL",
        ),
        "contrapartida": ct("não exigida", "não informado no edital"),
        "proponente_unemat": "Pesquisador efetivo da UNEMAT candidata-se individualmente; o contrato é firmado entre a fundação gestora indicada pelo Serrapilheira, o cientista, a instituição-sede (UNEMAT) e o Serrapilheira. Uma proposta por candidato por chamada e no máximo duas durante a elegibilidade.",
        "link_edital_pdf": "https://serrapilheira.org/ano/chamada-publica-no-10-2026-ciencia/",
        "etapas": et(
            ("Lançamento e início das pré-propostas (fase 1)", "2026-12-10"),
            ("Prazo final das pré-propostas (fase 1)", "2027-02-15"),
            ("Divulgação dos selecionados para a fase 2", "2027-03-26"),
            ("Prazo final das propostas completas (fase 2)", "2027-04-16"),
            ("Divulgação dos selecionados", "2027-06-25"),
            ("Início do apoio", "2027-07-30"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-15T15:00:00-03:00",
    },
    "mma-salas-verdes-chamada-01-2026": {
        "valor_por_proposta": vp(
            "não informado no edital (sem repasse financeiro do MMA)",
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital; a instituição deve dispor de espaço físico, infraestrutura mínima e equipe responsável pelas atividades",
        ),
        "proponente_unemat": "A UNEMAT (ou um campus/unidade) pode ser a instituição titular da Sala Verde: designa Coordenador(a) de Instituição Titular (e suplente) no SCA/MMA, apresenta o Projeto Político-Pedagógico e a Declaração de Compromisso assinada pelo representante legal.",
        "link_edital_pdf": "https://www.gov.br/mma/pt-br/composicao/secex/dea/programas-e-projetos/-salas-verdes/chamadas/chamada-das-salas-verdes-12026.pdf",
        "etapas": et(
            ("Solicitação de acesso ao Sistema Salas Verdes (SCA/MMA)", "2026-12-23"),
            ("Autorização do acesso pelo MMA (até)", "2026-12-18"),
            ("Preenchimento dos dados da instituição, da Sala Verde e do Projeto Político-Pedagógico", "2027-01-15"),
            ("Envio da documentação (início)", "2027-03-02"),
            ("Envio da documentação (fim)", "2027-03-09"),
            ("Resultado final", "2027-04-01"),
            ("Divulgação da lista final de Salas Verdes", "2027-04-02"),
        ),
        "prorrogado": True,
        "prazo_original": "2026-12-16",
        "prazo": "2026-12-23",
    },
    "capes-augm-edital-17-2026-chamada-02": {
        "valor_por_proposta": vp(
            "Até R$ 1.400.785,32 por projeto, ao longo de 4 anos (item 5.2 do Edital 17/2026): até R$ 10.000,00 por ano de manutenção, até R$ 50.000,00 por ano para missões de trabalho e até R$ 290.196,33 por ano para bolsas, somados os 15 projetos da chamada em R$ 21.011.779,80",
            1400785.32,
            "BRL",
        ),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT submete por meio de um coordenador brasileiro docente permanente de programa de pós-graduação com nota CAPES igual ou superior a 4 (para ser instituição principal, exige doutorado com nota igual ou superior a 4); sem esse requisito, pode entrar como instituição associada. Inscrição em inscricao.capes.gov.br.",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/copy_of_13052026_Edital_2819298_SEI_2819065_Edital_17_2026.pdf/@@display-file/file",
        "etapas": et(
            ("Abertura das inscrições da Chamada 02 (2027/2028)", "2027-02-01"),
            ("Cadastro de instituição brasileira ou estrangeira (até)", "2027-06-22"),
            ("Dúvidas sobre o edital (até)", "2027-06-25"),
            ("Fim das inscrições (17h de Brasília)", "2027-07-01"),
            ("Análise das propostas e divulgação do resultado (até)", "2027-12-31"),
            ("Início das atividades dos projetos (a partir de janeiro de 2028)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-07-01T17:00:00-03:00",
    },
    "transferegov-56925-minc-territorios-cultura-2026": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Exige indicação do MinC como proponente específico; a UNEMAT, como ente público estadual, só participa se indicada. Aderência da UNEMAT: não informado no edital / baixa, a confirmar.",
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=56925",
        "etapas": et(
            ("Início da janela de proponente específico", "2026-11-27"),
            ("Fim da janela de proponente específico", "2026-12-31"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2026-12-31",
    },
    "leakey-foundation-research-grants-2027-spring": {
        "valor_por_proposta": vp(
            "até US$ 20.000 (doutorandos) e até US$ 30.000 (pesquisadores com doutorado)",
            30000,
            "USD",
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital. A fundação não permite que a instituição desconte custos indiretos ou administrativos.",
        ),
        "proponente_unemat": "Candidatura individual do(a) pesquisador(a) com doutorado ou do(a) doutorando(a) avançado(a), afiliado(a) à UNEMAT (não é proposta institucional).",
        "link_edital_pdf": "https://leakeyfoundation.org/grants/research-grants/",
        "etapas": et(
            ("Submissão (ciclo de primavera)", "2027-01-10"),
            ("Resultado (meados de maio de 2027)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-01-10",
    },
    "cnpq-35-2026-desinformacao-digital": {
        "valor_por_proposta": vp(
            "R$ 285.000,00 por projeto em rede (R$ 171 mil em bolsas CNPq e restante em custeio e capital), 24 meses",
            285000,
            "BRL",
        ),
        "contrapartida": ct(
            "não exigida",
            "Obras civis e itens listados como contrapartida obrigatória da instituição de execução não são financiados; não há contrapartida financeira informada no edital.",
        ),
        "proponente_unemat": "Docente doutor(a) da UNEMAT, com vínculo formal e Lattes atualizado, como coordenador(a) da rede (UNEMAT como ICT Principal, por ter PPG stricto sensu) ou como pesquisador(a) de ICT Associada, com submissão no sistema do CNPq.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-35-2026/Chamada_35_2026.pdf",
        "etapas": et(
            ("Lançamento da Chamada", "2026-12-15"),
            ("Prazo para impugnação", "2026-12-28"),
            ("Submissão das propostas (até 23h59)", "2027-03-31"),
            ("Verificação de elegibilidade", "2027-04-01 a 2027-04-23"),
            ("Julgamento", "2027-04-26 a 2027-05-14"),
            ("Resultado preliminar", "2027-05-31"),
            ("Recurso administrativo (prazo final)", "2027-06-10"),
            ("Decisão final no DOU", "2027-07-15"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-03-31T23:59:00-03:00",
    },
    "eurohpc-eulac4uc-2027-casos-de-uso-conjuntos": {
        "valor_por_proposta": vp("até € 50.000 por projeto", 50000, "EUR"),
        "contrapartida": ct(
            "não informado",
            "não informado no edital (o edital cobre 100% dos custos diretos elegíveis de pessoal, sem custos indiretos)",
        ),
        "proponente_unemat": "A UNEMAT, como instituição de ensino superior brasileira, pode submeter sozinha ou em consórcio, conforme as regras de cada tema; cada entidade selecionada assina seu próprio acordo de subvenção.",
        "link_edital_pdf": "https://www.eurohpc-ju.europa.eu/document/download/151f300e-c5f5-47e5-8644-4201071bc0e9_en?filename=EUROHPC-EULAC4UC-2027.pdf",
        "etapas": et(
            ("Abertura da chamada", "2026-11-23"),
            ("Submissão (17h, horário de Bruxelas)", "2027-01-25"),
            ("Avaliação", "2027-02"),
            ("Divulgação dos resultados", "2027-03"),
            ("Assinatura dos acordos de subvenção", "2027-04"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-01-25T17:00:00+01:00",
    },
    "capes-28-2026-brasillinois": {
        "valor_por_proposta": vp(
            "Bolsa individual de doutorado-sanduíche: mensalidade US$ 1.300, seguro-saúde US$ 90/mês, adicional localidade US$ 400/mês, auxílio instalação US$ 1.300 e auxílio deslocamento US$ 1.260 (item 6.1)",
            None,
            "USD",
        ),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "Candidatura individual do(a) doutorando(a) da UNEMAT, com carta do orientador brasileiro e anuência do PPG; a UNEMAT precisa estar cadastrada no Sistema de Inscrições da CAPES (até 24/03/2027, se ainda não estiver).",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/edital_2945965_sei_2943660_edital_28_2026.pdf/@@display-file/file",
        "etapas": et(
            ("Cadastro de instituição no Sistema de Inscrições da CAPES (até)", "2027-03-24"),
            ("Dúvidas sobre o edital (até)", "2027-03-29"),
            ("Inscrição das propostas (17h de Brasília)", "2027-03-31"),
            ("Análise das propostas (até outubro de 2027)", None),
            ("Resultado preliminar (até)", "2027-10-30"),
            ("Resultado final (até)", "2027-11-30"),
            ("Início das atividades nos EUA (a partir de março de 2028)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-03-31T17:00:00-03:00",
    },
    "capes-29-2026-catedra-chico-mendes": {
        "valor_por_proposta": vp(
            "R$ 701.776,98 estimados por chamada, cobrindo a cátedra e os bolsistas indicados (item 5.1)",
            701776.98,
            "BRL",
        ),
        "contrapartida": ct(
            "não informado",
            "A Universidade de Birmingham concede estrutura de trabalho e isenção total de taxas acadêmicas e administrativas aos bolsistas brasileiros (item 6.3). Contrapartida da instituição brasileira: não informado no edital.",
        ),
        "proponente_unemat": "Candidatura individual de docente e orientador de PPG da UNEMAT reconhecido pela CAPES, na área ambiental; a UNEMAT precisa estar cadastrada no Sistema de Inscrições da CAPES (até 17/02/2027 na Chamada 01, se ainda não estiver).",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/edital_2945980_sei_2945324_edital_29_2026.pdf/@@display-file/file",
        "etapas": et(
            ("Chamada 01: cadastro de instituição (até)", "2027-02-17"),
            ("Chamada 01: dúvidas (até)", "2027-02-22"),
            ("Chamada 01: inscrição das propostas (17h de Brasília)", "2027-02-24"),
            ("Chamada 01: divulgação do resultado (até)", "2027-05-31"),
            ("Chamada 01: início das atividades (setembro a novembro de 2027)", None),
            ("Chamada 02: inscrição das propostas (17h de Brasília)", "2028-02-23"),
            ("Chamada 03: inscrição das propostas (17h de Brasília)", "2029-02-21"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-24T17:00:00-03:00",
    },
    "transferegov-57014-memp-infraestrutura-empreendedorismo": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "A UNEMAT, como administração pública estadual, pode cadastrar proposta voluntária ou por emenda parlamentar, se o objeto se enquadrar no uso previsto para a infraestrutura.",
        "link_edital_pdf": "https://api-publica.transferegov.gestao.gov.br/discricionarias/todos-programas?id_programa=57014",
        "etapas": et(
            ("Início do recebimento de propostas", "2026-12-14"),
            ("Fim do recebimento de propostas (voluntárias, emenda e proponente específico)", "2026-12-31"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2026-12-31",
    },
    "embrapii-cc-02-2026-ia-produtividade-industrial": {
        "valor_por_proposta": vp(
            "Até R$ 60.000.000,00 no período do credenciamento; até R$ 20.000.000,00 no primeiro ano",
            60000000.0,
            "BRL",
        ),
        "contrapartida": ct(
            "exige",
            "A Associação Tecnológica exige contribuições financeiras dos membros do setor privado de no mínimo 10% do valor aportado pela Embrapii/MCTI (seção 3). Aportes de outros parceiros como contrapartida econômica não têm percentual mínimo, mas são critério de avaliação.",
        ),
        "proponente_unemat": "Grupo de pesquisa da UNEMAT (ICT pública estadual), com anuência do representante legal da universidade; precisa comprovar os requisitos de histórico com a indústria, infraestrutura concentrada e cartas de empresas e ICTs parceiras.",
        "link_edital_pdf": "https://storage.googleapis.com/uploads-site-embrapii/2026/12/88aee682-chamada-centro-competencia-02_2026-inteligencia-artificial-v.0.pdf",
        "etapas": et(
            ("Abertura do processo de seleção", "2026-12-11"),
            ("Palestra de apresentação da chamada e esclarecimento de dúvidas", "2027-01-12"),
            ("Submissão da documentação da Etapa 1 (23h59 de Brasília)", "2027-02-19"),
            ("Resultado do enquadramento na Etapa 1", "2027-03-19"),
            ("Interposição de recursos da Etapa 1", "2027-03-30"),
            ("Submissão da proposta de credenciamento (Etapa 2)", "2027-05-14"),
            ("Resultado preliminar do credenciamento", "2027-08-06"),
            ("Resultado final do credenciamento", "2027-08-27"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-19T23:59:00-03:00",
    },
    "embrapii-cc-01-2026-minerais-criticos": {
        "valor_por_proposta": vp(
            "Até R$ 60.000.000,00 no período do credenciamento; até R$ 20.000.000,00 no primeiro ano",
            60000000.0,
            "BRL",
        ),
        "contrapartida": ct(
            "exige",
            "A Associação Tecnológica exige contribuições financeiras dos membros do setor privado de no mínimo 10% do valor aportado pela Embrapii/MCTI (seção 3). Aportes de outros parceiros como contrapartida econômica não têm percentual mínimo, mas são critério de avaliação.",
        ),
        "proponente_unemat": "Grupo de pesquisa da UNEMAT (ICT pública estadual), com anuência do representante legal da universidade; precisa comprovar os requisitos de histórico com a indústria, infraestrutura concentrada e cartas de empresas e ICTs parceiras.",
        "link_edital_pdf": "https://storage.googleapis.com/uploads-site-embrapii/2026/12/67ade353-chamada-centro-competencia-01_2026-minerais-criticos-rev0.pdf",
        "etapas": et(
            ("Abertura do processo de seleção", "2026-12-11"),
            ("Palestra de apresentação da chamada e esclarecimento de dúvidas", "2027-01-14"),
            ("Submissão da documentação da Etapa 1 (23h59 de Brasília)", "2027-03-05"),
            ("Resultado do enquadramento na Etapa 1", "2027-04-09"),
            ("Interposição de recursos da Etapa 1", "2027-04-16"),
            ("Submissão da proposta de credenciamento (Etapa 2)", "2027-05-26"),
            ("Resultado preliminar do credenciamento", "2027-09-02"),
            ("Resultado final do processo de credenciamento", "2027-09-30"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-03-05T23:59:00-03:00",
    },
    "fundacao-sicredi-projetos-incentivados-2026-pronon-pronas": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "UNEMAT como proponente de projeto PRONON ou PRONAS/PCD aprovado, se houver; a elegibilidade de instituição pública não é tratada expressamente no edital.",
        "link_edital_pdf": "https://fundacaosicredi.org.br/media/fundacao/filer_public/2026/07/31/edital_de_selecao_de_projetos_incentivados_-_2026.pdf",
        "etapas": et(
            ("Recebimento das propostas (cronograma original, até)", "2026-09-30"),
            ("Comunicado de retificação e prorrogação (PRONON e PRONAS/PCD)", "2026-12-09"),
            ("Fim das inscrições para PRONON e PRONAS/PCD (ano inferido: 2026; horário não informado)", "2026-12-22"),
        ),
        "prorrogado": True,
        "prazo_original": "2026-09-30",
        "prazo": "2026-12-22",
    },
    "tjmt-rosario-oeste-prestacoes-pecuniarias-08-2026": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "UNEMAT como entidade pública estadual (Reitoria, com o câmpus ou núcleo que executará o projeto com impacto na região de Rosário Oeste). Requerimento de cadastro pelo formulário do Anexo I, em PDF, para roe.diretoria@tjmt.jus.br.",
        "link_edital_pdf": "https://hellsgate.tjmt.jus.br/dje/diarioOficial/documento/12317-2026_CADERNO_ADMINISTRATIVO_DO_PODER_JUDICIARIO.pdf",
        "etapas": et(
            ("Disponibilização do Edital 08/2026-DF no DJE-MT (Ed. 12317)", "2026-12-11"),
            ("Fim do prazo de cadastro das entidades (30 dias úteis; estimativa do NICAP, a confirmar)", "2027-01-27"),
            ("Visita às entidades (até 60 dias úteis após o fim das inscrições)", None),
            ("Apresentação dos projetos pelas entidades cadastradas (até 10 dias úteis após a publicação da relação de cadastros)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-01-27",
    },
    "iwt-challenge-fund-evidence-round-12": {
        "valor_por_proposta": vp(
            "£ 20.000 a £ 150.000 por projeto (até 2 anos)",
            150000,
            "GBP",
        ),
        "contrapartida": ct(
            "exige",
            "O guia diz que os projetos devem buscar contrapartida (matched funding) de fontes públicas e/ou privadas, além de contribuições em espécie quantificadas, na medida do possível; não fixa percentual.",
        ),
        "proponente_unemat": "UNEMAT como organização líder, se aceita como universidade (a confirmar), ou como parceira de uma organização líder local, por exemplo uma OSC ou fundação de apoio. A candidatura é submetida pela organização líder no portal Flexi-Grant.",
        "link_edital_pdf": "https://iwt.challengefund.org.uk/media/hrenz1dk/r12-iwt-guidance-final-sept26-1.pdf",
        "etapas": et(
            ("Abertura das candidaturas (Round 12)", "2026-09-30"),
            ("Prazo de candidatura (23h59 GMT)", "2027-02-15"),
            ("Resultado (a partir do fim de junho de 2027)", None),
            ("Início dos projetos (a partir de)", "2027-09-01"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-15T23:59:00+00:00",
    },
    "seciteci-credenciamento-001-2026-instituicoes-ept": {
        "valor_por_proposta": vp(
            "não informado no edital (o aviso informa só o valor global estimado de R$ 44.859.777,00 e os valores por hora-aula/aluno)"
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no aviso publicado; edital completo não localizado",
        ),
        "proponente_unemat": "UNEMAT, como instituição de ensino de direito público (Reitoria), mediante envio dos documentos de habilitação à Comissão Especial de Credenciamento (cac@secitec.mt.gov.br).",
        "link_edital_pdf": "https://www.iomat.mt.gov.br/portal/edicoes/download/19501",
        "etapas": et(
            ("Publicação do aviso no DOE-MT nº 29.381", "2026-12-21"),
            ("Início da apresentação dos documentos de habilitação", "2026-12-22"),
            ("Prazo para impugnação do edital (até 18h)", "2026-12-30"),
        ),
        "prorrogado": False,
        "prazo_original": None,
    },
    "capes-31-2026-move-africa-projetos": {
        "valor_por_proposta": vp(
            "não informado no edital (o edital informa o total de até R$ 78.965.000,00 para os 100 projetos, a manutenção de até R$ 10.000,00 por ano por projeto e os valores das missões e bolsas)"
        ),
        "contrapartida": ct(
            "exige",
            "Não há contrapartida financeira percentual prevista; o edital trata obras civis e despesas de rotina (luz, água, telefone etc.) como contrapartida obrigatória da instituição de execução do projeto (item sobre despesas não financiáveis) e avalia 'infraestrutura e contrapartidas' no mérito. As instituições devem disponibilizar infraestrutura, local de trabalho e acesso a bibliotecas e laboratórios (item 7.5).",
        ),
        "proponente_unemat": "UNEMAT como instituição principal, por meio de coordenador(a) docente permanente de PPG com doutorado de nota CAPES igual ou superior a 4, ou como instituição associada de outra IES brasileira; carta de apoio da Pró-Reitoria de Pós-Graduação. Inscrição em inscricao.capes.gov.br; cadastro da instituição, se necessário, até 15/04/2027 (Primeira Chamada).",
        "link_edital_pdf": "https://www.gov.br/capes/pt-br/centrais-de-conteudo/editais/edital_2949935_site.pdf/@@display-file/file",
        "etapas": et(
            ("Publicação da página do programa e do Edital 31/2026", "2026-12-21"),
            ("Primeira Chamada: cadastro de instituição no Sistema de Inscrições da CAPES (até)", "2027-04-15"),
            ("Primeira Chamada: dúvidas sobre o edital (até)", "2027-04-15"),
            ("Primeira Chamada: início das inscrições", "2027-05-03"),
            ("Primeira Chamada: inscrição das propostas (17h de Brasília)", "2027-05-31"),
            ("Primeira Chamada: análise das propostas (até)", "2027-07-30"),
            ("Primeira Chamada: resultado preliminar (a partir de)", "2027-08-03"),
            ("Primeira Chamada: resultado final (a partir de)", "2027-08-16"),
            ("Primeira Chamada: início das atividades (a partir de março de 2028)", None),
            ("Segunda Chamada: cadastro de instituição (até)", "2028-02-15"),
            ("Segunda Chamada: inscrição das propostas (17h de Brasília)", "2028-03-30"),
            ("Segunda Chamada: início das atividades (a partir de março de 2029)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-05-31T17:00:00-03:00",
    },
    "cnpq-iciste-40-2026-brasil-russia": {
        "valor_por_proposta": vp(
            "Até R$ 1.400.000,00 por proposta, em bolsas e benefícios associados (até 3 projetos)",
            1400000,
            "BRL",
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital; as demais despesas necessárias à execução do projeto são de responsabilidade do(a) proponente e da instituição de execução (item 5.3.1)",
        ),
        "proponente_unemat": "Docente/pesquisador(a) doutor(a) da UNEMAT (ICT executora), como coordenador(a) brasileiro(a), com grupo russo parceiro que submeta proposta correspondente ao ICISTE. Submissão pela Plataforma Integrada Carlos Chagas.",
        "link_edital_pdf": "https://www.gov.br/cnpq/pt-br/chamadas/todas-as-chamadas/chamadas-2026/chamada-no-40-2026/ChamadaPblica4020262864695.pdf",
        "etapas": et(
            ("Lançamento da chamada no DOU e na página do CNPq", "2026-12-21"),
            ("Prazo para impugnação da chamada", "2027-01-04"),
            ("Data limite para submissão das propostas (23h59 de Brasília)", "2027-02-15"),
            ("Divulgação do resultado preliminar", "2027-03-23"),
            ("Prazo final para recurso administrativo", "2027-04-05"),
            ("Divulgação da decisão final", "2027-04-20"),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-02-15T23:59:00-03:00",
    },
    "tjmt-juvam-cuiaba-prestacoes-pecuniarias-01-2026": {
        "valor_por_proposta": vp(NI),
        "contrapartida": ct("não informado"),
        "proponente_unemat": "UNEMAT como entidade pública estadual (Reitoria). Requerimento de cadastramento (Anexo I do edital originário) presencial no JUVAM (Av. Hélio Ponce de Arruda, s/n, Centro Político Administrativo, Cuiabá/MT) ou por meio eletrônico, com confirmação de recebimento; e-mail juvam@tjmt.jus.br, telefone/WhatsApp (65) 3648-6880.",
        "link_edital_pdf": "https://hellsgate.tjmt.jus.br/dje/diarioOficial/documento/12295-2026_CADERNO_ADMINISTRATIVO_DO_PODER_JUDICIARIO.pdf",
        "etapas": et(
            ("Edital Público n. 01/2026 disponibilizado no DJE-MT (Ed. 12295)", "2026-11-06"),
            ("Edital de reabertura de prazo disponibilizado no DJE-MT (Ed. 12323)", "2026-12-21"),
            ("Fim do prazo de cadastramento das entidades (inclusive)", "2027-01-29"),
            ("Visita técnica às entidades (até 60 dias após o fim do cadastramento)", None),
            ("Apresentação de projetos (a partir de 10 dias após a publicação da relação de entidades com cadastro regular)", None),
        ),
        "prorrogado": False,
        "prazo_original": None,
        "prazo": "2027-01-29",
    },
    "rufford-small-grants-continuo": {
        "valor_por_proposta": vp(
            "1º RSG £ 7.000; 2º RSG £ 8.000; Booster £ 12.000; Completion £ 18.000",
            7000,
            "GBP",
        ),
        "contrapartida": ct(
            "não informado",
            "não informado no edital. A fundação pede evidência de cofinanciamento se não for a única fonte; a Completion Grant espera matching. Não há exigência explícita de contrapartida da UNEMAT no 1º RSG.",
        ),
        "proponente_unemat": "Candidatura individual do(a) conservacionista (mestrando, doutorando ou recém-formado), não da instituição.",
        "link_edital_pdf": "https://apply.ruffordsmallgrants.org/",
        "etapas": [],
        "prorrogado": False,
        "prazo_original": None,
    },
}

CAMPOS_FICHA = (
    "valor_por_proposta",
    "contrapartida",
    "proponente_unemat",
    "link_edital_pdf",
    "etapas",
    "verificado_em",
    "prorrogado",
    "prazo_original",
)


def aplicar(dados: dict[str, Any], verificado_em: str = HOJE) -> dict[str, Any]:
    ids_abertos = {op["id"] for op in dados["oportunidades"]}
    faltando = ids_abertos - set(FICHAS)
    extra = set(FICHAS) - ids_abertos
    if faltando:
        raise SystemExit(f"Fichas ausentes para: {sorted(faltando)}")
    if extra:
        raise SystemExit(f"Fichas órfãs (não estão abertas): {sorted(extra)}")
    for op in dados["oportunidades"]:
        ficha = FICHAS[op["id"]]
        for campo in CAMPOS_FICHA:
            if campo == "verificado_em":
                op[campo] = verificado_em
            else:
                op[campo] = ficha[campo]
        if ficha.get("prazo"):
            op["prazo"] = ficha["prazo"]
        if ficha.get("prazo_texto"):
            op["prazo_texto"] = ficha["prazo_texto"]
        op["data_atualizacao"] = verificado_em
    return dados


def main() -> None:
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    aplicar(dados)
    DADOS.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Atualizado {DADOS} com {len(dados['oportunidades'])} fichas.")


if __name__ == "__main__":
    main()
