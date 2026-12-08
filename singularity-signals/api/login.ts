import { createLoginHandler } from '../src/server/login';

export const config = { runtime: 'nodejs' };

const handler = createLoginHandler({ env: process.env });

export function POST(request: Request): Promise<Response> {
  return handler(request);
}
