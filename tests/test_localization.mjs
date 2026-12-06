import assert from "node:assert/strict";
import { test } from "node:test";
import { createLocale } from "../custom_components/empreinte/frontend/localization.js";

test("English Home Assistant profiles use English dashboard messages", () => {
  for (const language of ["en", "en-GB", "en-US"]) {
    const { translate } = createLocale(language);
    assert.equal(translate("Découvertes"), "Discoveries");
    assert.equal(translate("Lave-vaisselle"), "Dishwasher");
  }
});

test("French and unsupported profiles keep French messages", () => {
  for (const language of ["fr", "nl", undefined]) {
    const { translate } = createLocale(language);
    assert.equal(translate("Découvertes"), "Découvertes");
    assert.equal(translate("il y a {0} min", 5), "il y a 5 min");
  }
  assert.equal(createLocale("en").translate("Message inédit"), "Message inédit");
});

test("translated messages can reorder arguments without rewriting inserted labels", () => {
  const { translate } = createLocale("en");
  assert.equal(translate("encore {0}", "1 h"), "1 h left");
  assert.equal(translate("« {0} » fusionné dans « {1} »", "Cuisine {1}", "Salon"), "Merged “Cuisine {1}” into “Salon”");
});
