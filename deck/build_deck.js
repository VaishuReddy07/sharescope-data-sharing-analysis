// Build the 10-slide ShareScope recommendation deck from outputs/analysis.json.
// Usage: node deck/build_deck.js [analysis.json] [output.pptx]
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const IN = process.argv[2] || path.join(ROOT, "outputs", "analysis.json");
const OUT = process.argv[3] || path.join(ROOT, "outputs", "ShareScope_Recommendation_Deck.pptx");
const A = JSON.parse(fs.readFileSync(IN, "utf8"));

const THEME = {
  name: "ShareScope",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B1F24", lt1: "FFFFFF", dk2: "14304A", lt2: "EEF3F6",
    accent1: "0F7173", accent2: "E07A5F", accent3: "F2CC8F",
    accent4: "3D5A80", accent5: "81B29A", accent6: "98A6B3",
    hlink: "0F7173", folHlink: "3D5A80",
  },
};
const HEX = THEME.colors;
const SHORT = {
  connectors: "Cloud connectors",
  snowflake_sds: "Snowflake Sharing",
  delta_sharing: "Delta Sharing",
  clean_room: "Clean rooms",
  bucket_files: "Bucket files",
};
const CRIT_LABEL = { security: "Security", latency: "Latency", cost: "Cost", cross_cloud: "Cross-cloud", setup: "Setup" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.title = "ShareScope - Cloud data sharing recommendation";
pres.subject = "Market and competitive analysis of cloud data sharing methods";
pres.author = "Vaishnavi Putta";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- layouts ----------
const footer = (color) => ({ text: { text: "ShareScope  |  Cloud data sharing methods", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color } } });
pres.defineSlideMaster({
  title: "DARK",
  background: { color: HEX.dk2 },
  objects: [],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent3 },
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.lt1 },
  objects: [
    footer(HEX.accent6),
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent6 },
});

const addContent = (section, title) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
};
const text = (s, t, o) => s.addText(t, { isTextBox: true, fontSize: 14, color: C.text1, valign: "top", ...o });
const card = (s, x, y, w, h, fill) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 } });

const rank = A.ranking;
const recs = A.recommendations;
const methodById = Object.fromEntries(A.methods.map((m) => [m.method_id, m]));
const idByName = Object.fromEntries(A.methods.map((m) => [m.method, m.method_id]));

// ---------- 1. title ----------
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
text(s, "ShareScope", { x: 0.8, y: 1.6, w: 11, h: 0.6, fontSize: 18, color: HEX.accent3, bold: true, margin: 0 });
text(s, "Which data sharing method fits which customer need", { x: 0.8, y: 2.3, w: 11.5, h: 1.6, fontSize: 40, color: C.background1, bold: true, fontFace: THEME.headFontFace, margin: 0 });
text(s, "Comparing cloud connectors, Snowflake Secure Data Sharing, Databricks Delta Sharing, data clean rooms and bucket file sharing on security, latency, cost, cross-cloud reach and setup effort", { x: 0.8, y: 4.1, w: 10.5, h: 1.0, fontSize: 16, color: "D6E2EA", margin: 0 });
text(s, "Recommendation deck for decision-makers", { x: 0.8, y: 6.3, w: 8, h: 0.4, fontSize: 12, color: HEX.accent6, margin: 0 });

// ---------- 2. answer first ----------
pres.addSection({ title: "Recommendation" });
s = addContent("Recommendation", "No single method wins: match the method to the need");
const recW = 2.85, recGap = 0.2;
recs.forEach((r, i) => {
  const x = 0.6 + i * (recW + recGap);
  card(s, x, 1.55, recW, 3.75);
  text(s, r.customer_need, { x: x + 0.25, y: 1.75, w: recW - 0.5, h: 1.0, fontSize: 14, color: C.text2, bold: true, margin: 0 });
  text(s, SHORT[idByName[r.recommended_method]], { x: x + 0.25, y: 2.85, w: recW - 0.5, h: 0.9, fontSize: 24, color: C.accent1, bold: true, fontFace: THEME.headFontFace, margin: 0 });
  text(s, `Fit score ${r.fit_score.toFixed(2)} / 5`, { x: x + 0.25, y: 3.8, w: recW - 0.5, h: 0.4, fontSize: 14, color: C.text1, margin: 0 });
  text(s, r.runner_up === "-" ? "Only eligible method" : `Runner-up: ${SHORT[idByName[r.runner_up]]} (${r.runner_up_score.toFixed(2)})`, { x: x + 0.25, y: 4.3, w: recW - 0.5, h: 0.8, fontSize: 12, color: "5B6770", margin: 0 });
});
text(s, `Using the overall criteria weights (security 30%), ${rank[0].method} ranks first (${rank[0].weighted_score.toFixed(2)}) and ${rank[1].method} second (${rank[1].weighted_score.toFixed(2)}).`, { x: 0.6, y: 5.65, w: 12.1, h: 0.5, fontSize: 16, color: C.text1, margin: 0 });
s.addNotes("Lead with the answer: four customer needs, three different best methods. The rest of the deck shows how we got there.");

// ---------- 3. methods at a glance ----------
pres.addSection({ title: "Analysis" });
s = addContent("Analysis", "Five ways to share data, five different trade-offs");
A.methods.forEach((m, i) => {
  const y = 1.45 + i * 1.08;
  card(s, 0.6, y, 12.1, 0.95);
  s.addShape(pres.shapes.OVAL, { x: 0.8, y: y + 0.2, w: 0.55, h: 0.55, fill: { color: C.accent1 }, line: { color: C.accent1 } });
  text(s, String(i + 1), { x: 0.8, y: y + 0.2, w: 0.55, h: 0.55, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  text(s, SHORT[m.method_id], { x: 1.55, y: y + 0.12, w: 2.6, h: 0.7, fontSize: 16, bold: true, color: C.text2, valign: "middle", margin: 0 });
  text(s, [{ text: "+ ", options: { bold: true, color: C.accent1 } }, { text: m.strengths }], { x: 4.25, y: y + 0.08, w: 4.15, h: 0.8, fontSize: 12, valign: "middle", margin: 0 });
  text(s, [{ text: "- ", options: { bold: true, color: C.accent2 } }, { text: m.limitations }], { x: 8.5, y: y + 0.08, w: 4.05, h: 0.8, fontSize: 12, valign: "middle", margin: 0 });
});

// ---------- 4. criteria ----------
s = addContent("Analysis", "Security carries the most weight in the overall score");
s.addChart(pres.charts.BAR, [{ name: "Weight", labels: A.criteria.map((c) => c.criterion), values: A.criteria.map((c) => c.weight * 100) }], {
  x: 0.6, y: 1.5, w: 6.2, h: 5.0, barDir: "bar", chartColors: [HEX.accent1],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"', dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelColor: HEX.dk1,
  catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, catAxisOrientation: "maxMin",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, valAxisMaxVal: 40, valAxisMinVal: 0,
  showLegend: false, showTitle: true, title: "Criteria weights (%)", titleFontSize: 14, titleFontFace: "+mn-lt", titleColor: HEX.dk2,
});
A.criteria.forEach((c, i) => {
  const y = 1.55 + i * 1.0;
  text(s, c.criterion, { x: 7.2, y, w: 5.5, h: 0.35, fontSize: 14, bold: true, color: C.text2, margin: 0 });
  text(s, `5 = ${c.higher_is_better_means.charAt(0).toLowerCase()}${c.higher_is_better_means.slice(1)}`, { x: 7.2, y: y + 0.35, w: 5.5, h: 0.6, fontSize: 12, color: C.text1, margin: 0 });
});
s.addNotes("Every criterion is scored 1-5 where 5 is always better, so a cheap method scores high on cost.");

// ---------- 5. scorecard ----------
s = addContent("Analysis", "Scorecard: sharing and clean rooms lead on security");
const heat = (v) => ({ 1: "F4B6A6", 2: "F8D4C8", 3: "FBEFD5", 4: "CFE6DC", 5: "9CCFB9" })[v];
const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: "center", valign: "middle" } });
const rows = [[hdr("Method"), ...A.criteria_ids.map((c) => hdr(CRIT_LABEL[c])), hdr("Weighted")]];
rank.forEach((r) => {
  rows.push([
    { text: SHORT[r.method_id], options: { bold: true, color: HEX.dk2, valign: "middle" } },
    ...A.criteria_ids.map((c) => ({ text: String(r[c]), options: { align: "center", valign: "middle", fill: { color: heat(r[c]) } } })),
    { text: r.weighted_score.toFixed(2), options: { align: "center", valign: "middle", bold: true } },
  ]);
});
s.addTable(rows, { x: 0.6, y: 1.5, w: 12.1, colW: [3.0, 1.5, 1.5, 1.5, 1.5, 1.5, 1.6], rowH: 0.62, fontSize: 14, fontFace: "Calibri", border: { type: "solid", pt: 1, color: "FFFFFF" } });
text(s, "Scores 1-5, 5 = better (for cost and setup: cheapest / easiest). Weighted score uses the criteria weights on the previous slide.", { x: 0.6, y: 5.5, w: 12.1, h: 0.5, fontSize: 12, color: "5B6770", margin: 0 });

// ---------- 6. ranking ----------
s = addContent("Analysis", `${SHORT[rank[0].method_id]} ranks first overall; bucket files rank last`);
s.addChart(pres.charts.BAR, [{ name: "Weighted score", labels: rank.map((r) => SHORT[r.method_id]), values: rank.map((r) => r.weighted_score) }], {
  x: 0.6, y: 1.5, w: 7.4, h: 5.0, barDir: "bar", chartColors: [HEX.accent1, HEX.accent4, HEX.accent6, HEX.accent6, HEX.accent2], varyColors: true,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelColor: HEX.dk1,
  catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, catAxisOrientation: "maxMin",
  valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 5, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  showLegend: false, showTitle: true, title: "Weighted score (out of 5)", titleFontSize: 14, titleFontFace: "+mn-lt", titleColor: HEX.dk2,
});
card(s, 8.4, 1.6, 4.3, 4.8);
text(s, [
  { text: "What drives the ranking", options: { bold: true, color: C.text2, fontSize: 16, breakLine: true } },
  { text: "Zero-copy sharing keeps data in the provider's control and live, which is worth 50% of the weight.", options: { bullet: true, breakLine: true } },
  { text: "Delta Sharing gives up some control for the widest reach to other platforms.", options: { bullet: true, breakLine: true } },
  { text: "Clean rooms score low overall only because they trade speed and cost for privacy; for joins on personal data they are the only option.", options: { bullet: true, breakLine: true } },
  { text: "Bucket files copy data out of the provider's control and go stale between drops.", options: { bullet: true } },
], { x: 8.65, y: 1.8, w: 3.8, h: 4.5, fontSize: 13, paraSpaceAfter: 6, margin: 0 });

// ---------- 7. vendors ----------
pres.addSection({ title: "Market" });
s = addContent("Market", "Every major platform now pairs sharing with a clean room");
const vRows = [[hdr("Vendor"), hdr("Sharing offer"), hdr("Clean room offer"), hdr("How it is priced")]];
A.vendors.forEach((v) => vRows.push([
  { text: v.vendor, options: { bold: true, color: HEX.dk2, valign: "top" } },
  { text: v.sharing_offer, options: { valign: "top" } },
  { text: v.clean_room_offer, options: { valign: "top" } },
  { text: v.pricing_model, options: { valign: "top" } },
]));
s.addTable(vRows, { x: 0.6, y: 1.45, w: 12.1, colW: [1.6, 3.3, 3.5, 3.7], rowH: [0.45, 1.15, 1.15, 1.15, 1.15], fontSize: 13, fontFace: "Calibri", border: { type: "solid", pt: 1, color: "D9E1E7" }, fill: { color: HEX.lt1 }, margin: 0.06 });
text(s, "Sources: vendor documentation and pricing pages (Snowflake, Databricks, AWS, Google Cloud), checked Dec 2026.", { x: 0.6, y: 6.55, w: 12.1, h: 0.35, fontSize: 10, color: "5B6770", margin: 0 });

// ---------- 8. decision matrix ----------
pres.addSection({ title: "Decision" });
s = addContent("Decision", "Decision matrix: fit score of each method for each need");
const mids = A.methods.map((m) => m.method_id);
const dRows = [[hdr("Customer need"), ...mids.map((m) => hdr(SHORT[m]))]];
A.matrix.forEach((row) => {
  const best = Math.max(...mids.map((m) => row[m]));
  dRows.push([
    { text: row.customer_need, options: { bold: true, color: HEX.dk2, valign: "middle" } },
    ...mids.map((m) => ({
      text: row[m] === 0 ? "n/a" : row[m].toFixed(2),
      options: { align: "center", valign: "middle", bold: row[m] === best, color: row[m] === best ? HEX.lt1 : (row[m] === 0 ? "98A6B3" : HEX.dk1), fill: { color: row[m] === best ? HEX.accent1 : HEX.lt2 } },
    })),
  ]);
});
s.addTable(dRows, { x: 0.6, y: 1.5, w: 12.1, colW: [3.6, 1.7, 1.7, 1.7, 1.7, 1.7], rowH: 0.8, fontSize: 13, fontFace: "Calibri", border: { type: "solid", pt: 2, color: "FFFFFF" } });
text(s, "n/a = the method lacks the capability the need requires (for example, only clean rooms allow privacy-safe joins). Each need weights the five criteria differently; weights are in the Excel workbook.", { x: 0.6, y: 5.75, w: 12.1, h: 0.7, fontSize: 12, color: "5B6770", margin: 0 });

// ---------- 9. risks ----------
s = addContent("Decision", "Three risks to manage when rolling this out");
const risks = [
  ["Cross-region cost", "Sharing outside one region needs replication: duplicate storage, replication compute and egress fees.", "Model cost per customer before quoting; use auto-fulfillment and egress optimisation."],
  ["Platform lock-in", "Native sharing only reaches recipients on the same platform.", "Offer Delta Sharing open protocol or connectors for recipients on other platforms."],
  ["Privacy leakage", "Small result groups can re-identify people even from aggregates.", "Enforce minimum aggregation thresholds and approved query templates in clean rooms."],
];
risks.forEach((r, i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.55, 3.9, 4.3);
  s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.8, w: 0.6, h: 0.6, fill: { color: C.accent2 }, line: { color: C.accent2 } });
  text(s, "!", { x: x + 0.3, y: 1.8, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  text(s, r[0], { x: x + 0.3, y: 2.6, w: 3.3, h: 0.5, fontSize: 18, bold: true, color: C.text2, margin: 0 });
  text(s, r[1], { x: x + 0.3, y: 3.15, w: 3.3, h: 1.3, fontSize: 14, margin: 0 });
  text(s, [{ text: "Mitigation: ", options: { bold: true, color: C.accent1 } }, { text: r[2] }], { x: x + 0.3, y: 4.55, w: 3.3, h: 1.7, fontSize: 14, margin: 0 });
});

// ---------- 10. next steps ----------
pres.addSection({ title: "Close" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Close" });
text(s, "Decision requested and next steps", { x: 0.8, y: 0.7, w: 11.5, h: 0.9, fontSize: 34, bold: true, color: C.background1, fontFace: THEME.headFontFace, margin: 0 });
const steps = [
  ["Approve", `Adopt the need-based policy: ${recs.map((r) => SHORT[idByName[r.recommended_method]]).filter((v, i, a) => a.indexOf(v) === i).join(", ")} as the standard methods.`],
  ["Pilot", "Run a privacy-safe overlap pilot with one partner in a clean room (CleanRoom Lab prototype)."],
  ["Price", "Build the cost-per-customer model for cross-region sharing before quoting (SharePlan)."],
  ["Review", "Re-score methods every six months as vendor offers change."],
];
steps.forEach((st, i) => {
  const y = 2.0 + i * 1.15;
  s.addShape(pres.shapes.OVAL, { x: 0.8, y, w: 0.7, h: 0.7, fill: { color: C.accent3 }, line: { color: C.accent3 } });
  text(s, String(i + 1), { x: 0.8, y, w: 0.7, h: 0.7, fontSize: 20, bold: true, color: C.text2, align: "center", valign: "middle", margin: 0 });
  text(s, st[0], { x: 1.75, y: y + 0.02, w: 2.0, h: 0.66, fontSize: 20, bold: true, color: HEX.accent3, valign: "middle", margin: 0 });
  text(s, st[1], { x: 3.8, y: y + 0.02, w: 8.6, h: 0.66, fontSize: 16, color: C.background1, valign: "middle", margin: 0 });
});

(async () => {
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require("./apply_theme.js");
  await applyTheme(OUT, THEME);
  console.log(`Wrote ${OUT}`);
})().catch((e) => { console.error(e); process.exit(1); });
