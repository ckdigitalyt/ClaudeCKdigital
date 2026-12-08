import { createLogoutHandler } from '../src/server/login';

export const config = { runtime: 'nodejs' };

const handler = createLogoutHandler();

export function POST(request: Request): Promise<Response> {
  return handler(request);
}
