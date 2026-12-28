import { useSearchParams } from "react-router";

/** Returns these filters with one of them set, or removed when it has no value. */
function withFilter(from: URLSearchParams, name: string, value: string | null) {
  const next = new URLSearchParams(from);
  if (value) next.set(name, value);
  else next.delete(name);
  if (name !== "page") next.delete("page");
  return next;
}

/** The filters and the page of a list, which are part of the address. */
export function useFilters() {
  const [params, setParams] = useSearchParams();
  return {
    params,
    withParam: (name: string, value: string | null) => withFilter(params, name, value),
    // Starts from the address, because `params` can lack a change made a moment ago.
    change: (name: string, value: string | null) =>
      setParams(withFilter(new URLSearchParams(window.location.search), name, value), {
        replace: true,
      }),
    // The site is chosen for every page, and not in the list.
    clear: () => {
      const site = params.get("site");
      setParams(site ? { site } : {});
    },
  };
}
