// Carga do initialize: o teto segura e o excesso recebe 429, nunca 5xx.
// Rode contra o servidor local: k6 run tests/carga.k6.js
import http from "k6/http";
import { check } from "k6";

export const options = {
  vus: 20,
  duration: "15s",
  thresholds: {
    http_req_duration: ["p(95)<500"],
    checks: ["rate>0.99"],
  },
};

export default function () {
  const resposta = http.post(
    __ENV.ALVO || "http://127.0.0.1:8765/mcp",
    JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: {} }),
    { headers: { "Content-Type": "application/json" } }
  );
  check(resposta, {
    "200 dentro do teto ou 429 acima dele": (r) => r.status === 200 || r.status === 429,
    "sem 5xx": (r) => r.status < 500,
  });
}
