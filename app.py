"""Hotel Booking Management - Streamlit + SQLite.
Run with:  streamlit run app.py
"""
import re
from datetime import date, timedelta

import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Hotel Booking", page_icon="🏨", layout="wide")
db.init_db()

# ---------- helpers ----------
def show_confirmation(b):
    st.success("🎉 Booking confirmed!")
    st.subheader(f"Booking Reference: {b['booking_ref']}")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Hotel:** {b['hotel_name']} ({b['category']})")
        st.markdown(f"**Destination:** {b['destination']}")
        st.markdown(f"**Check-in:** {b['check_in']}")
        st.markdown(f"**Check-out:** {b['check_out']}")
        st.markdown(f"**Nights:** {b['nights']}")
    with c2:
        st.markdown(f"**Guest:** {b['guest_name']}")
        st.markdown(f"**Email:** {b['email']}")
        st.markdown(f"**Phone:** {b['phone']}")
        st.markdown(f"**Guests:** {b['guests']}")
        st.markdown(f"**Status:** {b['status']}")
    st.markdown(f"### Total: ₹{b['total_price']:,.0f}")
    st.caption(f"Booked on {b['created_at']} · Please save your booking reference.")


# ---------- pages ----------
def page_book():
    st.title("🏨 Find & Book a Hotel")

    # Filters
    c1, c2, c3 = st.columns(3)
    destination = c1.selectbox("Destination", ["All"] + db.get_destinations())
    category = c2.selectbox("Hotel category", ["All"] + db.get_categories())
    max_price = c3.slider("Max price per night (₹)", 500, 15000, 15000, step=500)

    hotels = db.search_hotels(
        None if destination == "All" else destination,
        None if category == "All" else category,
        max_price,
    )

    st.subheader(f"{len(hotels)} hotel(s) found")
    for h in hotels:
        with st.container(border=True):
            a, b, c = st.columns([3, 2, 1])
            a.markdown(f"**{h['name']}**  \n📍 {h['destination']} · ⭐ {h['category']}")
            b.markdown(f"**₹{h['price_per_night']:,.0f}** / night")
            if c.button("Book", key=f"book_{h['id']}"):
                st.session_state.selected_hotel = h
                st.session_state.pop("confirmation", None)

    # Booking form
    hotel = st.session_state.get("selected_hotel")
    if hotel:
        st.divider()
        st.subheader(f"Book: {hotel['name']} ({hotel['destination']})")
        with st.form("booking_form"):
            name = st.text_input("Guest name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            d1, d2, d3 = st.columns(3)
            check_in = d1.date_input("Check-in", min_value=date.today(), value=date.today())
            check_out = d2.date_input("Check-out", min_value=date.today() + timedelta(days=1),
                                      value=date.today() + timedelta(days=1))
            guests = d3.number_input("Guests", min_value=1, max_value=10, value=1)
            submitted = st.form_submit_button("Confirm Booking")

        if submitted:
            if not name.strip() or not email.strip() or not phone.strip():
                st.error("Please fill in name, email and phone.")
            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                st.error("Please enter a valid email address.")
            elif not re.match(r"^\+?\d{7,15}$", phone.strip()):
                st.error("Please enter a valid phone number (7-15 digits).")
            elif check_out <= check_in:
                st.error("Check-out must be after check-in.")
            else:
                st.session_state.confirmation = db.create_booking(
                    hotel, name.strip(), email.strip(), phone.strip(),
                    check_in, check_out, int(guests),
                )
                st.session_state.pop("selected_hotel", None)
                st.rerun()

    if "confirmation" in st.session_state:
        st.divider()
        show_confirmation(st.session_state.confirmation)


def page_my_booking():
    st.title("🔎 Check / Cancel Booking")
    ref = st.text_input("Enter your booking reference (e.g. HB1A2B3C4D)")
    if ref:
        booking = db.get_booking(ref)
        if not booking:
            st.warning("No booking found with that reference.")
        else:
            show_confirmation(booking)
            if booking["status"] == "Confirmed" and st.button("Cancel this booking"):
                db.cancel_booking(ref)
                st.rerun()


def page_admin():
    st.title("🛠️ Admin - All Bookings")
    bookings = db.get_all_bookings()
    if not bookings:
        st.info("No bookings yet.")
        return
    df = pd.DataFrame(bookings)
    m1, m2, m3 = st.columns(3)
    m1.metric("Total bookings", len(df))
    m2.metric("Confirmed", int((df["status"] == "Confirmed").sum()))
    m3.metric("Revenue (confirmed)", f"₹{df.loc[df['status'] == 'Confirmed', 'total_price'].sum():,.0f}")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ---------- navigation ----------
page = st.sidebar.radio("Menu", ["Book a Hotel", "My Booking", "Admin"])
if page == "Book a Hotel":
    page_book()
elif page == "My Booking":
    page_my_booking()
else:
    page_admin()
