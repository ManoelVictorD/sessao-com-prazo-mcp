/* Orcamento de performance da demonstracao: soma dos arquivos servidos. */
import { readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const orcamento = JSON.parse(readFileSync(join(raiz, "scripts", "perf-budget.json"), "utf8"));
let total = 0;
for (const arquivo of orcamento.arquivos) {
  const tamanho = statSync(join(raiz, arquivo)).size;
  console.log(`${arquivo}: ${tamanho} bytes`);
  total += tamanho;
}
console.log(`total: ${total} bytes, teto: ${orcamento.teto_bytes} bytes`);
if (total > orcamento.teto_bytes) {
  console.error("perf-budget FALHOU: teto estourado");
  process.exit(1);
}
console.log("perf-budget OK");
