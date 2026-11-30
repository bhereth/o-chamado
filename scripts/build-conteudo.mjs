// Builds data/fotos.json from data/fotos.csv, and data/historias.json from the files in historias/.
// Runs before every `quarto render` (see pre-render in _quarto.yml), so adding a photo or a story
// only needs the file plus one line (or one text file) — no code.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { areaKey, baseArea, createRegistry, parseTags, indexPhotos, findSender } from "./photo-tags.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const p = (f) => path.join(root, f);
// Rewrite a file only when its content changed. On Windows, a file that was just read (by
// `quarto preview`, the editor or a virus scan) can briefly refuse to be opened for writing,
// failing with "UNKNOWN: unknown error, open"; so wait a moment and try again a few times.
const writeIfChanged = (file, text) => {
  let old = null;
  try { old = fs.readFileSync(file, "utf8"); } catch {}
  if (old === text) return;
  for (let tentativa = 1; ; tentativa++) {
    try { fs.writeFileSync(file, text); return; }
    catch (e) {
      if (tentativa >= 6 || !["UNKNOWN", "EBUSY", "EPERM"].includes(e.code)) throw e;
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 250 * tentativa); // brief pause
    }
  }
};
const avisos = [];

// ---------- Photos ----------

// Where a photo appears on the site comes only from its tags (area:, zone:, missionary:,
// arrival:, departure:) plus its month; every photo also appears in the Fotos section.

// CSV reader: comma or semicolon (Excel in Portuguese saves with ";"), quoted fields, UTF-8 with or without BOM.
function lerCsv(texto) {
  texto = texto.replace(/^﻿/, "");
  const primeira = texto.split(/\r?\n/, 1)[0];
  const sep = (primeira.match(/;/g) || []).length > (primeira.match(/,/g) || []).length ? ";" : ",";
  const linhas = [];
  let campo = "", linha = [], aspas = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (aspas) {
      if (c === '"' && texto[i + 1] === '"') { campo += '"'; i++; }
      else if (c === '"') aspas = false;
      else campo += c;
    } else if (c === '"') aspas = true;
    else if (c === sep) { linha.push(campo); campo = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && texto[i + 1] === "\n") i++;
      linha.push(campo); campo = "";
      if (linha.some((x) => x.trim() !== "")) linhas.push(linha);
      linha = [];
    } else campo += c;
  }
  linha.push(campo);
  if (linha.some((x) => x.trim() !== "")) linhas.push(linha);
  const cab = linhas.shift().map((h) => h.trim().toLowerCase());
  return linhas.map((l, n) => ({ ...Object.fromEntries(cab.map((h, i) => [h, (l[i] ?? "").trim()])), __linha: n + 2 }));
}

// "Élder Hereth" → "do Élder…" / "Elder Hereth"; "Síster X" → "da Síster…".
const artigo = (nome) => /^(síster|sister|irmã|presidente? woodward e)/i.test(nome) ? "da" : /^(élder|elder|presidente|irmão|bispo|o )/i.test(nome) ? "do" : "de";
const emIngles = (nome) => nome.replace(/^Élder\b/, "Elder").replace(/^Síster\b/, "Sister").replace(/^Presidente\b/, "President");

const fotos = [];
const tagRegistry = createRegistry(JSON.parse(fs.readFileSync(p("data/quadro.json"), "utf8")));
const tagErrors = [];
for (const r of lerCsv(fs.readFileSync(p("data/fotos.csv"), "utf8"))) {
  const onde = `data/fotos.csv, linha ${r.__linha}`;
  if (!r.arquivo) { avisos.push(`${onde}: falta o nome do arquivo.`); continue; }
  const arq = r.arquivo.replace(/^\/?(images|fotos)\//, "");
  if (!fs.existsSync(p("fotos/" + arq))) { avisos.push(`${onde}: arquivo fotos/${arq} não encontrado.`); continue; }
  let mes = null;
  if (r.mes) {
    const m = r.mes.match(/^(\d{4})-(\d{1,2})$/) || r.mes.match(/^(\d{1,2})\/(\d{4})$/);
    if (!m) avisos.push(`${onde}: mês "${r.mes}" não reconhecido (use 1999-08).`);
    else mes = m[1].length === 4 ? `${m[1]}-${m[2].padStart(2, "0")}` : `${m[2]}-${m[1].padStart(2, "0")}`;
  }
  const quem = r.cortesia || "";
  // With a licence: "Foto: author, licence". With only a link (a published source): "Foto: source".
  // Otherwise the photo was shared by someone: "Foto: cortesia do/da …".
  const credito = r.licenca
    ? [`Foto: ${quem}, ${r.licenca}`, `Photo: ${emIngles(quem)}, ${r.licenca}`]
    : quem && r.link ? [`Foto: ${quem}`, `Photo: ${emIngles(quem)}`]
    : quem ? [`Foto: cortesia ${artigo(quem)} ${quem}`, `Photo courtesy of ${emIngles(quem)}`] : ["", ""];
  const parsedTags = parseTags(r.tags, tagRegistry);
  tagErrors.push(...parsedTags.errors.map(e => `${onde}: ${e}`));
  // Who sent it ("Photos submitted" in their window): from the courtesy name, or a sender: tag when the name isn't enough.
  if (quem && !r.licenca && !r.link && !parsedTags.tags.some(t => t.type === "sender")) {
    const s = findSender(quem, tagRegistry);
    if (s.id) parsedTags.tags.push({ type: "sender", id: s.id });
    else avisos.push(`${onde}: a cortesia "${quem}" ${s.ambiguous ? `serve para mais de um missionário; acrescente a tag ${s.ambiguous.map(i => "sender:" + i).join(" ou ")}` : "não corresponde a nenhum missionário da lista; se for de um deles, acrescente a tag sender:<id>"}.`);
  }
  fotos.push({
    src: "fotos/" + arq,
    pt: r.legenda_pt || r.legenda_en || "",
    en: r.legenda_en || r.legenda_pt || "",
    credito, link: r.link || null, mes, tags: parsedTags.tags,
  });
}
const csvField = value => `"${String(value).replace(/"/g, '""')}"`;
writeIfChanged(p("data/photo-tag-reference.csv"), "tag,label,context\n" + tagRegistry.map(e => [e.type + ":" + e.id, e.label, e.contexts.join(" / ")].map(csvField).join(",")).join("\n") + "\n");

// ---------- Stories ----------

// One bilingual .json file per story in historias/ (files whose name starts with "_", like the template, are skipped):
// { id, author, area, approximateMonth, tags, languages: { en|pt-BR: { title, area?, paragraphs } }, source? }
// A story missing one language still shows (in the other one), with a warning.
// Each story becomes { id, autor, area, mes, ano, tags, pt, en, diario }, where pt/en are { titulo, paragrafos } or null.
// Its tags use the same types as photos (area:, zone:, missionary:), and a photo joins a story with story:<id>.
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const inline = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/\*(.+?)\*/g, "<em>$1</em>");
const lerMes = (s, onde) => {
  if (!s) return null;
  const m = String(s).match(/^(\d{4})-(\d{1,2})$/);
  if (!m) { avisos.push(`${onde}: mês "${s}" não reconhecido (use 1999-08).`); return null; }
  return `${m[1]}-${m[2].padStart(2, "0")}`;
};
const historias = [];
const dirH = p("historias");
if (fs.existsSync(dirH)) {
  for (const nome of fs.readdirSync(dirH).filter((f) => !f.startsWith("_")).sort()) {
    const onde = `historias/${nome}`;
    if (!nome.endsWith(".json")) {
      if (/\.(md|txt|docx?)$/i.test(nome)) avisos.push(`${onde}: as histórias agora são só em .json bilíngue; copie historias/_modelo.json (este arquivo não entrou no site).`);
      continue;
    }
    const txt = fs.readFileSync(path.join(dirH, nome), "utf8").replace(/^﻿/, "").replace(/\r\n/g, "\n");
    let j;
    try { j = JSON.parse(txt); } catch (e) { avisos.push(`${onde}: JSON inválido (${e.message}).`); continue; }
    const lingua = (l) => l && l.title ? { titulo: l.title.trim(), area: l.area || null, paragrafos: (l.paragraphs || []).map((par) => inline(par.trim())).filter(Boolean) } : null;
    const pt = lingua(j.languages?.["pt-BR"] ?? j.languages?.pt), en = lingua(j.languages?.en);
    if (!pt && !en) { avisos.push(`${onde}: falta "title" em languages.en ou languages.pt-BR.`); continue; }
    if (!pt || !en) avisos.push(`${onde}: falta o texto em ${pt ? "inglês (languages.en)" : "português (languages.pt-BR)"}; a história aparece só em ${pt ? "português" : "inglês"}.`);
    const id = j.id || nome.replace(/\.json$/, "");
    if (id !== nome.replace(/\.json$/, "")) avisos.push(`${onde}: o "id" (${id}) é diferente do nome do arquivo.`);
    const mes = lerMes(j.approximateMonth, onde);
    const h = { id, autor: j.author || "", area: j.area || "", mes, ano: mes ? mes.slice(0, 4) : String(j.year || ""), tagsTexto: j.tags, pt, en, diario: Boolean(j.source) };
    if (historias.some((x) => x.id === h.id)) { avisos.push(`${onde}: o id "${h.id}" já é usado por outra história.`); continue; }
    const parsed = parseTags(h.tagsTexto, tagRegistry);
    tagErrors.push(...parsed.errors.map((e) => `${onde}: ${e}`));
    delete h.tagsTexto;
    historias.push({ ...h, tags: parsed.tags });
  }
}
historias.sort((a, b) => String(a.mes || a.ano).localeCompare(String(b.mes || b.ano)) || (a.pt || a.en).titulo.localeCompare((b.pt || b.en).titulo, "pt"));

// A photo's story:<id> tag must name a story that exists.
const idsHistorias = new Set(historias.map((h) => h.id));
fotos.forEach((f) => f.tags.filter((t) => t.type === "story" && !idsHistorias.has(t.id)).forEach((t) =>
  tagErrors.push(`data/fotos.csv, ${f.src}: Unknown tag "story:${t.id}". Use the "id" of a file in historias/.`)));

if (tagErrors.length) throw new Error("Photo and story tags must be corrected before rendering:\n" + tagErrors.join("\n"));
writeIfChanged(p("data/fotos.json"), JSON.stringify({ geradoDe: "data/fotos.csv (não edite este arquivo; edite a planilha)", fotos, porTag: indexPhotos(fotos) }, null, 1) + "\n");
writeIfChanged(p("data/historias.json"), JSON.stringify({ geradoDe: "historias/*.json (não edite este arquivo)", historias }, null, 1) + "\n");

// ---------- Site search ----------

// data/busca.json: the missionaries and areas the site's search button finds (see the search script in _quarto.yml).
// Missionaries come from the mission list, plus the board names not matched to anyone on it (id null).
const quadro = JSON.parse(fs.readFileSync(p("data/quadro.json"), "utf8"));
const semRegistro = new Set();
const areasBusca = new Map();
for (const s of quadro.snapshots) for (const z of s.zonas) for (const a of z.areas) {
  for (const d of a.dupla) if (!d.id) semRegistro.add(d.n);
  if (z.especial || !a.nome) continue;
  const k = areaKey(a.nome, z.nome);
  if (!areasBusca.has(k)) areasBusca.set(k, { nome: baseArea(a.nome), zonas: [] });
  const zonas = areasBusca.get(k).zonas;
  if (!zonas.includes(z.nome)) zonas.push(z.nome);
}
writeIfChanged(p("data/busca.json"), JSON.stringify({
  pessoas: [
    ...quadro.missionarios.map((m) => ({ id: m.id, nome: `${m.titulo} ${m.plaqueta}`, nac: m.nacionalidade, chegada: m.chegada, saida: m.saida })),
    ...[...semRegistro].map((n) => ({ id: null, n, nome: n.replace(/^E\s+/, "Élder ").replace(/^S\s+/, "Síster ") })),
  ],
  areas: [...areasBusca.values()],
}) + "\n");

console.log(`[build-conteudo] ${fotos.length} fotos, ${historias.length} histórias${avisos.length ? `, ${avisos.length} aviso(s):` : "."}`);
for (const a of avisos) console.log("  ⚠ " + a);
