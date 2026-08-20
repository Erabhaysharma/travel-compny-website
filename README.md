# Travel Company Backend

This is the backend for a travel company website. It handles the website's data, trip information, bookings/inquiries, and other services required by the frontend.

The backend is built with Python and provides APIs that the frontend can use to display and manage travel-related information.

## What This Project Does

The backend mainly handles:

* Travel and destination information
* Previous trip/gallery information
* Customer enquiries and booking requests
* Contact form submissions
* Travel services and facilities
* Google Drive integration for storing and fetching trip images
* Database operations
* API communication with the frontend

The frontend does not directly communicate with the database or Google Drive. It sends requests to this backend, and the backend handles the required operation.



Frontend
   ↓
GET /previous-trips
   ↓
Backend
   ↓
Database / Google Drive
   ↓
Trip information + image information
   ↓
Frontend displays the trips
```

## Database

The application uses a relational database to store the website's structured information.





