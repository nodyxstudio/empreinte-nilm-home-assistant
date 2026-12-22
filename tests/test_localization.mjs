import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { LANGUAGES, createLocale, format, pickLanguage } from "../custom_components/empreinte/frontend/localization.js";

const FRONT = new URL("../custom_components/empreinte/frontend/", import.meta.url);
const TRANSLATED = LANGUAGES.filter(code => code !== "fr");
const dictionary = async code => (await import(new URL(code + ".js", FRONT).href)).default;
const english = await dictionary("en");

test("English Home Assistant profiles use English dashboard messages", async () => {
  for (const language of ["en", "en-GB", "en-US"]) {
    const { translate } = await createLocale(language);
    assert.equal(translate("Découvertes"), "Discoveries");
    assert.equal(translate("Lave-vaisselle"), "Dishwasher");
  }
});

test("every language is used for its regional profiles", async () => {
  const dishwasher = { de: "Geschirrspüler", es: "Lavavajillas", it: "Lavastoviglie", nl: "Vaatwasser", pt: "Máquina de lavar louça" };
  for (const [code, name] of Object.entries(dishwasher)) {
    for (const language of [code, code.toUpperCase(), code + "-XX", code + "_XX"])
      assert.equal((await createLocale(language)).translate("Lave-vaisselle"), name);
  }
  assert.equal((await createLocale("pt-BR")).locale, "pt-BR");
});

test("French keeps French messages, other languages fall back to English", async () => {
  for (const language of ["fr", "fr-CA", undefined]) {
    const { translate } = await createLocale(language);
    assert.equal(translate("Découvertes"), "Découvertes");
    assert.equal(translate("il y a {0} min", 5), "il y a 5 min");
  }
  assert.equal(pickLanguage("sv"), "en");
  assert.equal((await createLocale("en")).translate("Message inédit"), "Message inédit");
});

test("translated messages can reorder arguments without rewriting inserted labels", async () => {
  const { translate } = await createLocale("en");
  assert.equal(translate("encore {0}", "1 h"), "1 h left");
  assert.equal(translate("« {0} » fusionné dans « {1} »", "Cuisine {1}", "Salon"), "Merged “Cuisine {1}” into “Salon”");
});

test("plurals follow the number, or the French plural marker", () => {
  assert.equal(format("{0} {0|Tag|Tage}", [1]), "1 Tag");
  assert.equal(format("{0} {0|Tag|Tage}", [3]), "3 Tage");
  assert.equal(format("{0|erkannt|alle erkannt}", [""]), "erkannt");
  assert.equal(format("{0|erkannt|alle erkannt}", ["s"]), "alle erkannt");
});

test("every language has the same messages, placeholders and tags", async () => {
  const numbers = (text, re) => new Set([...text.matchAll(re)].map(m => m[1]));
  for (const code of TRANSLATED) {
    const messages = await dictionary(code);
    assert.deepEqual(Object.keys(messages), Object.keys(english), code);
    for (const [key, text] of Object.entries(messages)) {
      const wanted = numbers(key, /\{(\d)\}/g), used = numbers(text, /\{(\d)[|}]/g);
      const endings = numbers(key, /\p{L}\{(\d)\}/gu);              // « jour{1} » : la marque du pluriel français
      for (const i of used) assert.ok(wanted.has(i), `${code}: {${i}} en trop dans « ${key} »`);
      for (const i of wanted) assert.ok(used.has(i) || endings.has(i), `${code}: {${i}} manque dans « ${key} »`);
      for (const tag of ["<b>", "</b>"]) assert.equal(text.split(tag).length, key.split(tag).length, `${code}: ${tag} dans « ${key} »`);
      assert.ok(!text.includes('"'), `${code}: guillemet droit dans « ${key} »`);
    }
  }
});

test("every message shown by the panel is translated", () => {
  for (const file of ["app.js", "empreinte-panel.js"]) {
    const source = readFileSync(new URL(file, FRONT), "utf8");
    for (const [, key] of source.matchAll(/translate\("((?:[^"\\]|\\.)*)"/g))
      if (/\p{L}{2}/u.test(key.replace(/\{\d\}|k?Wh?\b/g, ""))) assert.ok(Object.hasOwn(english, key), `sans traduction : « ${key} »`);
  }
});
