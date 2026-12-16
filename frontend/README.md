# GrantTrack frontend (Phase 2)

Vue 3, Vite, vue-router and plain fetch.

## Pages

| URL | Who | What it does |
|---|---|---|
| / | Everyone | Eligibility, countdown, Apply now |
| /register | Guests | Sign up with university e-mail |
| /login | Guests | Log in |
| /change-password | Logged in | Change password |
| /apply | Students | Application form and documents |
| /my-application | Students | Application status |
| /admin | Admins | Counts and list of applications |

## Run on a laptop

1. Start PostgreSQL with CN_Project/schema.sql and seed.sql loaded.
2. In CN_Project, start the backend:

       uvicorn app.main:app --host 127.0.0.1 --port 8000

3. In frontend:

       npm ci
       npm run dev

4. Open http://localhost:5173

## How it connects

The code uses relative URLs (/api/v1/...). Vite forwards them to port 8000 in development. On the VMs, Nginx does the same, so no CORS setup is needed.

The login token is in an HttpOnly cookie, which JavaScript cannot read. The app asks /api/v1/auth/me who is logged in. If the session expires, it opens the login page.

## Build for VM1

    npm run build

Copy the dist folder to /var/www/app on VM1.

## Test accounts

Student: bscs25001@gmail.com / Test@1234
Admin: ahmed@gmail.com / Admin@1234
