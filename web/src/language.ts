import { createContext } from "preact";
import { useContext } from "preact/hooks";
import type { Locale } from "../../.cache/paraglide/runtime";

export const Language = createContext<Locale>("zh-HK");

export function useLanguage() {
  return { locale: useContext(Language) };
}
