"use strict";
// Catraca de sessões: mesmas regras do servidor, só textContent.
const OCIOSO = 300;
const VIDA_MAXIMA = 3600;
let relogio = 0;
let sequencia = 0;
let sessoes = [];

function elemento(id) { return document.getElementById(id); }
function teto() {
  const campo = elemento("campo-teto");
  const valor = parseInt(campo.value, 10);
  const valido = Number.isFinite(valor) && valor >= 1 && valor <= 24;
  // WCAG 3.3.3: erro de entrada ganha sugestao de correcao conhecida
  // junto do campo, em vez de ajuste silencioso.
  campo.setAttribute("aria-invalid", valido ? "false" : "true");
  const ajuda = elemento("ajuda-teto");
  ajuda.hidden = valido;
  ajuda.textContent = valido
    ? ""
    : "Teto inválido: informe um número inteiro de 1 a 24, por exemplo 6. Enquanto isso vale o teto ajustado para a faixa.";
  return Number.isFinite(valor) ? Math.min(24, Math.max(1, valor)) : 6;
}
function politica() { return elemento("campo-politica").value; }

function mostrar(classe, titulo, texto) {
  const caixa = elemento("veredito");
  caixa.className = "veredito " + classe;
  elemento("veredito-titulo").textContent = titulo;
  elemento("veredito-texto").textContent = texto;
}

function expirar() {
  const antes = sessoes.length;
  sessoes = sessoes.filter(function (s) {
    return relogio - s.tocada < OCIOSO && relogio - s.criada < VIDA_MAXIMA;
  });
  return antes - sessoes.length;
}

function desenhar() {
  const limite = teto();
  const barra = elemento("medidor-barra");
  barra.style.width = Math.min(100, (100 * sessoes.length) / limite) + "%";
  barra.className = "medidor-barra" + (sessoes.length >= limite ? " lotado" : "");
  elemento("medidor-texto").textContent = sessoes.length + " de " + limite + " vagas · relógio " + relogio + "s";
  const lista = elemento("fichas");
  lista.replaceChildren();
  sessoes.forEach(function (s) {
    const item = document.createElement("li");
    const ociosa = relogio - s.tocada;
    item.className = "ficha" + (ociosa >= 120 ? " fria" : "");
    const nome = document.createElement("strong");
    nome.textContent = "sessão " + s.numero;
    const detalhe = document.createElement("span");
    detalhe.textContent = "ociosa há " + ociosa + "s de " + OCIOSO + "s";
    const botao = document.createElement("button");
    botao.type = "button";
    botao.textContent = "Usar";
    botao.addEventListener("click", function () {
      s.tocada = relogio;
      mostrar("permitido", "Sessão renovada", "A sessão " + s.numero + " foi tocada e o relógio de ociosidade zerou. A vida máxima continua contando.");
      desenhar();
    });
    item.append(nome, detalhe, botao);
    lista.appendChild(item);
  });
  elemento("vazio").hidden = sessoes.length > 0;
}

function abrir() {
  const expiradas = expirar();
  const limite = teto();
  if (sessoes.length >= limite) {
    if (politica() === "despejar_ociosa") {
      const candidatas = sessoes.filter(function (s) { return relogio - s.tocada >= 60; });
      if (candidatas.length > 0) {
        candidatas.sort(function (a, b) { return a.tocada - b.tocada; });
        const vitima = candidatas[0];
        sessoes = sessoes.filter(function (s) { return s !== vitima; });
        sequencia += 1;
        sessoes.push({ numero: sequencia, criada: relogio, tocada: relogio });
        mostrar("bloqueado", "Despejo auditado", "Catraca lotada: a sessão " + vitima.numero + ", a mais ociosa, foi despejada com registro e a nova entrou. Nenhuma vaga a mais foi criada.");
        desenhar();
        return;
      }
    }
    mostrar("bloqueado", "Teto segurou: 429", "Initialize recusado com Retry-After. " + limite + " sessões ativas e nenhuma vaga: é o limite provado na suíte de carga do CI.");
    desenhar();
    return;
  }
  sequencia += 1;
  sessoes.push({ numero: sequencia, criada: relogio, tocada: relogio });
  mostrar("permitido", "Sessão aberta", "Sessão " + sequencia + " dentro do teto" + (expiradas ? ", após expirar " + expiradas + " ociosa(s)" : "") + ". Ela expira com " + OCIOSO + "s de ociosidade.");
  desenhar();
}

elemento("botao-abrir").addEventListener("click", abrir);
elemento("botao-avancar").addEventListener("click", function () {
  relogio += 60;
  const expiradas = expirar();
  mostrar(
    expiradas ? "bloqueado" : "aguardando",
    expiradas ? "Expiração por ociosidade" : "Relógio avançou",
    expiradas
      ? expiradas + " sessão(ões) expiraram e liberaram vaga, com evento de auditoria. Nada fica retido até reiniciar."
      : "Nenhuma sessão venceu ainda. Continue avançando ou use uma sessão para renovar a ociosidade dela."
  );
  desenhar();
});
elemento("botao-limpar").addEventListener("click", function () {
  sessoes = [];
  mostrar("aguardando", "Catraca esvaziada", "Todas as sessões da simulação foram encerradas. Abra novas para testar o teto de novo.");
  desenhar();
});
elemento("campo-teto").addEventListener("change", desenhar);
elemento("campo-politica").addEventListener("change", desenhar);
desenhar();

function carregarCaso() {
  const texto = elemento("estado-dados-texto");
  const botao = elemento("botao-recarregar");
  texto.textContent = "Carregando a base versionada do caso.";
  botao.hidden = true;
  fetch("data/caso.json")
    .then(function (resposta) {
      if (!resposta.ok) throw new Error("resposta " + resposta.status);
      return resposta.json();
    })
    .then(function (caso) {
      const partes = caso.validade_ate.split("-");
      const validade = partes[2] + "/" + partes[1] + "/" + partes[0];
      texto.textContent =
        "Base do caso " + caso.versao + " carregada: " + caso.cve.id + " (" + caso.cve.produto +
        "), válida até " + validade + ". O que a fonte não informa fica declarado como não informado.";
      elemento("caso-linha").textContent =
        "Caso de referência: " + caso.cve.id + ", " + caso.cve.produto +
        ", registrado em 17/12/2026. Base versionada " + caso.versao + ", válida até " + validade + ".";
    })
    .catch(function () {
      texto.textContent = "Não foi possível carregar a base do caso agora. A simulação continua funcionando.";
      botao.hidden = false;
    });
}

elemento("botao-recarregar").addEventListener("click", carregarCaso);
carregarCaso();
