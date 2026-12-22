// Le texte français sert de clé et de secours. Une langue = un fichier <code>.js à côté de celui-ci, avec les mêmes clés.
const V = new URL(import.meta.url).search;
const LOCALES = { fr: "fr-FR", en: "en-GB", de: "de-DE", es: "es-ES", it: "it-IT", nl: "nl-NL", pt: "pt-PT" };
export const LANGUAGES = Object.keys(LOCALES);

// La langue du profil Home Assistant (« de », « de-CH »…). Une langue pas encore traduite passe en anglais.
export function pickLanguage(language) {
  const code = String(language || "fr").toLowerCase().split(/[-_]/)[0];
  return Object.hasOwn(LOCALES, code) ? code : "en";
}

// {0} : un argument. {0|jour|jours} : le premier texte si l'argument 0 vaut 1 (ou est vide), sinon le second.
// Les arguments insérés ne sont jamais relus : un nom d'appareil qui contient {1} reste tel quel.
export function format(text, args) {
  return text.replace(/\{(\d+)(?:\|([^|{}]*)\|([^|{}]*))?\}/g, (token, i, one, many) =>
    i >= args.length ? token : one === undefined ? args[i] : args[i] === "" || Number(args[i]) === 1 ? one : many);
}

export async function createLocale(language) {
  const code = pickLanguage(language);
  const messages = code === "fr" ? {} : (await import(new URL(code + ".js" + V, import.meta.url).href)).default;
  return {
    language: code,
    locale: /^pt[-_]br$/i.test(language) ? "pt-BR" : LOCALES[code],
    translate(message, ...args) {
      const text = Object.hasOwn(messages, message) ? messages[message] : message;
      return args.length ? format(text, args) : text;
    },
  };
}
