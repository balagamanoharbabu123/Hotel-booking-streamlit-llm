"""Database helpers (SQLite)."""
import sqlite3
import uuid
from datetime import datetime

DB_FILE = "hotel.db"

SAMPLE_HOTELS = [
    # name, destination, category, price per night (INR)
    ("Taj Palace", "Delhi", "5-Star", 12000),
    ("The Leela Residency", "Delhi", "4-Star", 7000),
    ("City Comfort Inn", "Delhi", "3-Star", 3000),
    ("Budget Stay Delhi", "Delhi", "Budget", 1200),
    ("Sea Pearl Resort", "Goa", "5-Star", 11000),
    ("Palm Beach Hotel", "Goa", "4-Star", 6500),
    ("Sunset Villa", "Goa", "3-Star", 3500),
    ("Backpackers Hostel Goa", "Goa", "Budget", 900),
    ("Lake View Grand", "Udaipur", "5-Star", 14000),
    ("Heritage Haveli", "Udaipur", "4-Star", 6000),
    ("Royal Rest", "Udaipur", "3-Star", 2800),
    ("Himalaya Heights", "Manali", "4-Star", 5500),
    ("Snow Valley Lodge", "Manali", "3-Star", 2500),
    ("Pine Budget Stay", "Manali", "Budget", 1000),
]


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and insert sample hotels on first run."""
    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS hotels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                destination TEXT NOT NULL,
                category TEXT NOT NULL,
                price_per_night REAL NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_ref TEXT UNIQUE NOT NULL,
                hotel_id INTEGER NOT NULL,
                guest_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                check_in TEXT NOT NULL,
                check_out TEXT NOT NULL,
                nights INTEGER NOT NULL,
                guests INTEGER NOT NULL,
                total_price REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmed',
                created_at TEXT NOT NULL,
                FOREIGN KEY (hotel_id) REFERENCES hotels (id)
            )"""
        )
        count = conn.execute("SELECT COUNT(*) FROM hotels").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO hotels (name, destination, category, price_per_night) VALUES (?, ?, ?, ?)",
                SAMPLE_HOTELS,
            )


def get_destinations():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT destination FROM hotels ORDER BY destination").fetchall()
    return [r["destination"] for r in rows]


def get_categories():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM hotels ORDER BY category").fetchall()
    return [r["category"] for r in rows]


def search_hotels(destination=None, category=None, max_price=None):
    query = "SELECT * FROM hotels WHERE 1=1"
    params = []
    if destination:
        query += " AND destination = ?"
        params.append(destination)
    if category:
        query += " AND category = ?"
        params.append(category)
    if max_price:
        query += " AND price_per_night <= ?"
        params.append(max_price)
    query += " ORDER BY price_per_night"
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def create_booking(hotel, guest_name, email, phone, check_in, check_out, guests):
    nights = (check_out - check_in).days
    total = nights * hotel["price_per_night"]
    ref = "HB" + uuid.uuid4().hex[:8].upper()
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO bookings
               (booking_ref, hotel_id, guest_name, email, phone, check_in, check_out,
                nights, guests, total_price, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Confirmed', ?)""",
            (ref, hotel["id"], guest_name, email, phone, str(check_in), str(check_out),
             nights, guests, total, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
    return get_booking(ref)


def get_booking(ref):
    with get_conn() as conn:
        row = conn.execute(
            """SELECT b.*, h.name AS hotel_name, h.destination, h.category, h.price_per_night
               FROM bookings b JOIN hotels h ON h.id = b.hotel_id
               WHERE b.booking_ref = ?""",
            (ref.strip().upper(),),
        ).fetchone()
    return dict(row) if row else None


def get_all_bookings():
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT b.booking_ref, b.guest_name, b.email, b.phone, h.name AS hotel,
                      h.destination, b.check_in, b.check_out, b.nights, b.guests,
                      b.total_price, b.status, b.created_at
               FROM bookings b JOIN hotels h ON h.id = b.hotel_id
               ORDER BY b.id DESC"""
        ).fetchall()
    return [dict(r) for r in rows]


def cancel_booking(ref):
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE bookings SET status = 'Cancelled' WHERE booking_ref = ? AND status = 'Confirmed'",
            (ref.strip().upper(),),
        )
    return cur.rowcount > 0
