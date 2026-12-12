# GrantTrack frontend (Phase 2, chunk 1)

Vue 3 + Vite + vue-router + plain fetch. This chunk has two pages:

- `/` home: eligibility criteria, countdown timer, Apply now
- `/login` login for students and admins (uses the Phase 1 backend as it is)

## Run on your laptop

1. Start the Phase 1 backend on 127.0.0.1:8000 (inside `CN_Project`):
   `uvicorn app.main:app --host 127.0.0.1 --port 8000`
2. Put this `frontend` folder next to `CN_Project`, then:
   ```
   cd frontend
   npm install
   npm run dev
   ```
3. Open http://localhost:5173. Vite forwards every `/api` request to the backend
   (see `vite.config.js`), so the code only ever uses relative URLs like `/api/v1/auth/login`.

Test logins from `seed.sql`: `bscs25001@gmail.com` / `Test@1234` (student),
`ahmed@gmail.com` / `Admin@1234` (admin).

## Change the deadline and criteria

Edit `src/config.js`: `APPLICATION_DEADLINE` drives the countdown, `ELIGIBILITY` is the list on the home page.

## How login works

`POST /api/v1/auth/login` sets the JWT in an HttpOnly cookie. JavaScript cannot read that
cookie, so the app calls `GET /api/v1/auth/me` to learn the current user and role.

## Production build (for VM1)

`npm run build` makes the `dist` folder, which is later copied to `/var/www/app` on VM1.
