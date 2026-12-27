import type { Locale } from "../.cache/paraglide/runtime";

export const site = "https://maa4zoek3.chocology.dev/";
export const repository = "https://github.com/chocochu/maa4zoek3-font";
export const pages = { "zh-HK": "./", en: "en.html" };

export function pageInfo(locale: Locale, title: string, description: string, imageAlt: string) {
  const url = new URL(pages[locale], site).href;
  return {
    title,
    url,
    meta: {
      description,
      "og:title": title,
      "og:description": description,
      "og:url": url,
      "og:locale": locale === "en" ? "en_US" : "zh_HK",
      "og:locale:alternate": locale === "en" ? "zh_HK" : "en_US",
      "og:image:alt": imageAlt,
      "twitter:title": title,
      "twitter:description": description,
      "twitter:image:alt": imageAlt,
    },
  };
}
