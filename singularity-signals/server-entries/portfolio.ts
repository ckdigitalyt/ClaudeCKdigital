import { createPortfolioHandler } from '../src/server/portfolio';

export const config = { runtime: 'nodejs', maxDuration: 20 };

const handler = createPortfolioHandler({ env: process.env });

export function GET(request: Request): Promise<Response> {
  return handler(request);
}
