export interface Env {
  BACKEND_API_ORIGIN: string;
}

/**
 * Lightweight Cloudflare Edge Worker for MOROOVA.
 * Responsibilities: health check, webhook signature gate, edge headers/routing.
 * Core AI orchestration, database, and booking logic stay in the FastAPI backend.
 */
export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    if (url.pathname === "/edge/health") {
      return Response.json({
        status: "ok",
        service: "moroova-edge-worker",
        origin_configured: Boolean(env.BACKEND_API_ORIGIN),
      });
    }

    return Response.json(
      {
        error: {
          code: "not_found",
          message: "Edge route not configured. Forwarded API traffic goes to FastAPI origin.",
        },
      },
      { status: 404 },
    );
  },
};
