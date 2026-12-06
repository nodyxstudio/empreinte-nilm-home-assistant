const { default: english } = await import(new URL("en.js" + new URL(import.meta.url).search, import.meta.url).href);

export function createLocale(language) {
  const isEnglish = typeof language === "string" && /^en(?:-|$)/i.test(language);
  return {
    language: isEnglish ? "en" : "fr",
    locale: isEnglish ? "en-GB" : "fr-FR",
    // French source messages are the fallback. Arguments retain the caller's escaping.
    translate(message, ...args) {
      const text = isEnglish && Object.hasOwn(english, message) ? english[message] : message;
      return args.length ? text.replace(/\{(\d+)\}/g, (token, i) => i < args.length ? args[i] : token) : text;
    },
  };
}
