print(">>> STARTING TRAVEL API <<<")
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import trips, previous_trips, book_seat, notify_me, explore

app = FastAPI(
    title="Travel Company API",
    description="Backend for upcoming trips, previous trips, seat booking, notify-me, and explore destinations.",
    version="1.0.0",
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


@app.get("/")
def health_check():
    return {"status": "ok", "service": "travel-company-api"}

#a4-travel-drive@a4-travel.iam.gserviceaccount.com
#this is api for python
