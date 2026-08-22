"""
Centralizes gallery syncing so the exact same logic runs whether it's
triggered by an API call (create/update) or by the background scheduler
that keeps everything in sync automatically. That's what lets the client
just paste a Drive folder link into the database and have images show up
on their own -- no one has to remember to hit an endpoint.
"""

from datetime import datetime, timezone
from app.db import supabase
from app.services.drive_service import fetch_images_from_folder

# Every table that has a (gallery_drive_link, gallery_images, gallery_synced_at) trio.
GALLERY_TABLES = ["previous_trips", "explore_destinations"]


def sync_gallery_for_row(table: str, row: dict) -> dict:
    """Re-fetches images from Drive for one row and saves them. Raises on failure."""
    link = row.get("gallery_drive_link")
    if not link:
        return row

    images = fetch_images_from_folder(link)
    update = {
        "gallery_images": images,
        "gallery_synced_at": datetime.now(timezone.utc).isoformat(),
    }
    res = supabase.table(table).update(update).eq("id", row["id"]).execute()
    return res.data[0]


def sync_all_galleries() -> None:
    """
    Re-syncs every row, in every gallery-bearing table, that currently has
    a Drive link set. Runs on a schedule (see main.py) so new photos added
    to a Drive folder -- or a link pasted straight into Supabase -- show up
    within a few minutes without anyone calling the API by hand.
    """
    for table in GALLERY_TABLES:
        try:
            rows = (
                supabase.table(table)
                .select("id, gallery_drive_link")
                .not_.is_("gallery_drive_link", "null")
                .execute()
            )
        except Exception as e:
            # A Supabase hiccup here must never be able to crash the app
            # (this also runs once at startup, before the server is serving
            # requests) -- just skip this table and try again next interval.
            print(f"[gallery sync] Could not fetch rows for {table}: {e}")
            continue

        for row in rows.data or []:
            try:
                sync_gallery_for_row(table, row)
                print(f"[gallery sync] OK: {table} {row['id']}")
            except Exception as e:
                # One bad link (bad share permissions, deleted folder, etc.)
                # should never stop the rest of the batch from syncing.
                print(f"[gallery sync] FAILED: {table} {row['id']} -> {e}")