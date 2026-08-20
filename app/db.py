from supabase import create_client, Client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

# Using the SERVICE ROLE key because this client only ever runs on your
# backend server, never in the browser. It bypasses Row Level Security,
# which is fine here since our RLS policies only restrict writes anyway.
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
