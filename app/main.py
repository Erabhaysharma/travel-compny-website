from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from app.routers import trips, previous_trips, book_seat, notify_me, explore, payments, services,facilities
from app.services.gallery_service import sync_all_galleries


scheduler = BackgroundScheduler()

# How often to re-check every Drive gallery link for new/changed photos.
# Lower = fresher galleries but more Drive API calls; 10 min is a sane default.
GALLERY_SYNC_INTERVAL_MINUTES = 10


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Sync once immediately on startup so nothing waits for the first interval...
    sync_all_galleries()
    # ...then keep re-syncing automatically in the background forever. This is
    # what lets a client paste a Drive folder link straight into Supabase (or
    # via the API) and see photos appear on their own -- no endpoint to hit.
    scheduler.add_job(sync_all_galleries, "interval", minutes=GALLERY_SYNC_INTERVAL_MINUTES)
    scheduler.start()

    yield

    scheduler.shutdown()


app = FastAPI(
    title="Travel Company API",
    description="Backend for upcoming trips, previous trips, seat booking, notify-me, and explore destinations.",
    version="1.0.0",
    lifespan=lifespan,
)

# During development allow everything; before going live, replace "*"
# with your actual frontend domain(s), e.g. ["https://yourtravelsite.com"].
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trips.router)
app.include_router(previous_trips.router)
app.include_router(book_seat.router)
app.include_router(notify_me.router)
app.include_router(explore.router)
app.include_router(payments.router)
app.include_router(services.router)
app.include_router(facilities.router)


@app.get("/")
def health_check():
    return {"status": "ok", "service": "travel-company-api"}