/* Axe na demonstracao: violacao critical ou serious reprova. */
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(raiz, "tools-axe", "package.json"));
const { JSDOM } = require("jsdom");
const axeSource = readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const html = readFileSync(join(raiz, "docs", "index.html"), "utf8");

const dom = new JSDOM(html, { url: "https://manoelvictord.github.io/sessao-com-prazo-mcp/", runScripts: "outside-only" });
dom.window.eval(axeSource);
const resultado = await dom.window.axe.run(dom.window.document, {
  resultTypes: ["violations"],
});
const graves = resultado.violations.filter((v) => ["critical", "serious"].includes(v.impact));
for (const violacao of resultado.violations) {
  console.log(`${violacao.impact}: ${violacao.id} (${violacao.nodes.length} nos)`);
}
if (graves.length > 0) {
  console.error(`axe-check FALHOU: ${graves.length} violacoes critical/serious`);
  process.exit(1);
}
console.log("axe-check OK: zero violacoes critical/serious");
