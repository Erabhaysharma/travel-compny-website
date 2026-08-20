# Travel Company Backend — Supabase + FastAPI

## What's inside

**Tables (`schema.sql`):**
| Table | Purpose |
|---|---|
| `upcoming_trips` | "Next Trip" cards — destination, description, registration status (open/closed), category (free text: adventure/worship/explore...), timing (next/later), thumbnail |
| `previous_trips` | Past trip log — destination, date, summary, gallery (auto-pulled from a Drive folder link) |
| `book_seat_requests` | Submissions from the "Book Seat" button — name, address, email, phone |
| `notify_me_requests` | Submissions from the "Notify Me" button on trips marked `later` |
| `explore_destinations` | Blog-style destination pages — long description + Drive gallery |

**API (`app/`):** FastAPI routers, one per table, full CRUD where it makes sense (public GETs, admin POST/PUT/DELETE).

## Setup

### 1. Create the tables
Open your Supabase project → **SQL Editor** → paste the contents of `schema.sql` → Run.

### 2. Backend environment
```bash
cd travel-backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```
Fill in `.env`:
- `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` — from Supabase **Project Settings → API**. Use the **service_role** key (not `anon`), since this runs server-side only and needs to write to tables that don't have public insert policies.

### 3. Google Drive gallery auto-fetch (for previous_trips + explore_destinations)
1. Google Cloud Console → create/select a project → enable the **Google Drive API**.
2. **IAM & Admin → Service Accounts** → create one → **Keys → Add Key → JSON** → download it.
3. Save that file as `google_service_account.json` in the `travel-backend/` folder (same level as `requirements.txt`).
4. For every Drive folder you'll link as a gallery: right-click the folder in Drive → **Share** → paste the service account's email (the `client_email` field inside the JSON) → give it **Viewer** access.
5. When admin creates/updates a record with a `gallery_drive_link`, the API auto-lists every image in that folder and caches the results in `gallery_images`. Hit `POST /previous-trips/{id}/sync-gallery` (or the `/explore/{id}/sync-gallery` equivalent) any time new photos are added to re-pull.

### 4. Run it
```bash
uvicorn app.main:app --reload
```
Visit `http://localhost:8000/docs` — full interactive Swagger UI for every endpoint, ready to test.

## Endpoint map

```
GET/POST           /trips
GET/PUT/DELETE      /trips/{id}

GET/POST           /previous-trips
GET/PUT/DELETE      /previous-trips/{id}
POST               /previous-trips/{id}/sync-gallery

POST               /book-seat
GET                /book-seat?trip_id=...
DELETE             /book-seat/{id}

POST               /notify-me
GET                /notify-me?trip_id=...
DELETE             /notify-me/{id}

GET/POST           /explore
GET/PUT/DELETE      /explore/{id}
POST               /explore/{id}/sync-gallery
```

## Notes / decisions made for you

- **`category` is a free-text field**, not a fixed dropdown table — since you said "admin add which type of travel," this lets the admin type any category (adventure, worship, explore, trekking, etc.) without needing a code change. If you'd rather lock it to a fixed list managed from a separate table, that's a quick change (happy to do it — just say the word).
- **RLS (Row Level Security)** is turned on with public *read-only* policies for `upcoming_trips`, `previous_trips`, and `explore_destinations`. `book_seat_requests` and `notify_me_requests` have no public policy at all — only your backend's service-role key can write to them, so form spam can't hit Supabase directly.
- **No admin auth is wired up yet** — right now anyone who can reach your API can call the admin (POST/PUT/DELETE) endpoints. Before going live you'll want to protect those routes (Supabase Auth + an `is_admin` check, or a simple API-key header for the admin panel). Flag this before deploying.
- **CORS is wide open (`*`)** for local development — tighten `allow_origins` to your real frontend domain before production.
- Drive images are returned as `https://drive.google.com/uc?export=view&id=...` — works as a direct `<img src>` as long as the file is at least link-viewable. If you'd rather serve them via Supabase Storage instead of hot-linking Drive long-term, that's also doable later.
