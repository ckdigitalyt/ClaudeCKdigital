import { useEffect, useState } from 'preact/hooks';

export type Page = 'board' | 'table' | 'method';

export interface Route {
  page: Page;
  stock: string | null;
}

export function parseRoute(loc: Location = location): Route {
  const p = loc.pathname.replace(/\/+$/, '');
  const page: Page = p === '/table' ? 'table' : p === '/method' ? 'method' : 'board';
  const stock = new URLSearchParams(loc.search).get('s');
  return { page, stock };
}

export function hrefFor(page: Page, stock?: string | null): string {
  const path = page === 'board' ? '/' : `/${page}`;
  return stock ? `${path}?s=${encodeURIComponent(stock)}` : path;
}

export function navigate(page: Page, stock: string | null = null, replace = false): void {
  const url = hrefFor(page, stock);
  if (replace) history.replaceState(null, '', url);
  else history.pushState(null, '', url);
  window.dispatchEvent(new Event('ss:route'));
}

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parseRoute());
  useEffect(() => {
    const on = () => setRoute(parseRoute());
    window.addEventListener('popstate', on);
    window.addEventListener('ss:route', on);
    return () => {
      window.removeEventListener('popstate', on);
      window.removeEventListener('ss:route', on);
    };
  }, []);
  return route;
}
