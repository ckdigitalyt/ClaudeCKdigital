import { expect, type Page } from '@playwright/test';
import type { PortfolioPayload } from '../../src/lib/types';

export const CODE = 'e2e-pass-123';

export async function login(page: Page): Promise<void> {
  await page.goto('/');
  await expect(page).toHaveURL(/\/login$/);
  await page.fill('#code', CODE);
  await page.click('#submit');
  await expect(page).toHaveURL(/\/$/);
  await page.waitForSelector('[data-testid=card]');
}

export async function api(page: Page): Promise<PortfolioPayload> {
  const res = await page.request.get('/api/portfolio');
  expect(res.status()).toBe(200);
  return (await res.json()) as PortfolioPayload;
}

export async function ids(page: Page, selector: string): Promise<string[]> {
  return page.locator(selector).evaluateAll((els) => els.map((e) => e.getAttribute('data-id') ?? ''));
}
