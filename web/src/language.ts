import { createContext } from "preact";
import { useContext, useLayoutEffect, useState } from "preact/hooks";
import type { Locale } from "../../.cache/paraglide/runtime";
import { m } from "../../.cache/paraglide/messages";
import { pageInfo, pages } from "../site";

export const Language = createContext<Locale>("zh-HK");

export function useLanguage() {
  return { locale: useContext(Language) };
}

export function usePageLanguage() {
  const [locale, setLocale] = useState<Locale>(
    document.documentElement.lang === "en" ? "en" : "zh-HK",
  );
  useLayoutEffect(() => {
    function restore() {
      setLocale(location.pathname.endsWith("/" + pages.en) ? "en" : "zh-HK");
    }
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, []);

  useLayoutEffect(() => {
    const options = { locale };
    const page = pageInfo(
      locale,
      m.page_title({}, options),
      m.page_description({}, options),
      m.page_image({}, options),
    );
    document.documentElement.lang = locale;
    document.title = page.title;
    document.querySelector('link[rel="canonical"]')?.setAttribute("href", page.url);
    for (const [key, value] of Object.entries(page.meta)) {
      document
        .querySelector(`meta[name="${key}"], meta[property="${key}"]`)
        ?.setAttribute("content", value);
    }
  }, [locale]);

  function switchLanguage(next: Locale) {
    // Keep the active game, guide anchor and any unsubmitted input in place.
    history.replaceState(history.state, "", pages[next] + location.search + location.hash);
    setLocale(next);
  }
  return { locale, switchLanguage };
}
