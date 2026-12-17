// pptxgenjs lets you pick the deck's fonts but always writes Office's default colour
// palette into the theme. That means any shape coloured with a theme colour (accent1,
// dk2, ...) shows up in Office blue and orange instead of the ShareScope colours.
// This opens the saved .pptx (it's just a zip file) and swaps in our own palette.
//
// Usage from build_deck.js:  await applyTheme("deck.pptx", THEME)
// THEME = { name, colors: { dk1, lt1, dk2, lt2, accent1..accent6, hlink, folHlink } }
// Colours are 6-digit hex without the "#".
const fs = require("fs");

// jszip is installed as a dependency of pptxgenjs, so load it from there.
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));

const SLOTS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3",
               "accent4", "accent5", "accent6", "hlink", "folHlink"];

function paletteXml(colors) {
  return SLOTS.map((slot) => {
    const hex = colors[slot];
    if (!/^[0-9A-Fa-f]{6}$/.test(hex || "")) {
      throw new Error(`Theme colour ${slot} must be 6 hex digits, got "${hex}"`);
    }
    return `<a:${slot}><a:srgbClr val="${hex.toUpperCase()}"/></a:${slot}>`;
  }).join("");
}

async function applyTheme(file, theme) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const part = "ppt/theme/theme1.xml";
  let xml = await zip.file(part).async("string");

  const name = String(theme.name || "Custom").replace(/[&<>"]/g, "");
  xml = xml.replace(/<a:clrScheme name="[^"]*">[\s\S]*?<\/a:clrScheme>/,
                    `<a:clrScheme name="${name}">${paletteXml(theme.colors)}</a:clrScheme>`);
  xml = xml.replace(/<a:theme ([^>]*)name="[^"]*"/, `<a:theme $1name="${name}"`);

  zip.file(part, xml);
  const out = await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" });
  fs.writeFileSync(file, out);
}

module.exports = { applyTheme };
