# MOROOVA — Public Website Architecture

- **Framework:** Next.js App Router + React + TypeScript + CSS Modules (`apps/web`).
- **Deployment Target:** Cloudflare Workers via OpenNext (no Node-only native modules in Server Components; all API calls go through `NEXT_PUBLIC_API_URL`).
- **Rendering:** Static/Server Components for public discovery (`/`, `/destinations`, `/experiences`); Client Components only for interactive chat, auth, trip editing, filters, and voice/map boundaries.
- **State:** `AuthProvider` holds session state cleanly and refreshes tokens via `/api/v1/auth/refresh`.
- **Accessibility & Responsiveness:** Mobile-first breakpoints (`640px`, `960px`, `1200px`), semantic landmarks, ARIA labels, keyboard-accessible nav and forms.
