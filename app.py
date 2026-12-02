import asyncio
import os
from datetime import date, timedelta
from urllib.parse import urlencode

# Use the Windows certificate store so corporate or locally trusted CAs work
# with Requests while TLS verification remains enabled.
import truststore
truststore.inject_into_ssl()

import streamlit as st
from dotenv import load_dotenv

from itinerary import render_itinerary
from main import create_plan
from providers.duffel import DuffelClient, DuffelError

load_dotenv()

st.set_page_config(page_title="Travel Concierge", page_icon="✈️", layout="centered")
st.markdown(
    """
    <style>
      .block-container {max-width: 900px; padding-top: 2.5rem; padding-bottom: 3rem;}
      .intro {color: #627182; margin-top: -.5rem; margin-bottom: 1.5rem;}
      [data-testid="stMetric"] {background: #f5f7fa; border: 1px solid #e7ebf0;
        padding: 12px 16px; border-radius: 10px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✈️ Travel Concierge")
st.markdown('<p class="intro">Search flights and stays for your next trip.</p>', unsafe_allow_html=True)

with st.form("travel_search"):
    route_left, route_right = st.columns(2)
    with route_left:
        origin = st.text_input("From", "Delhi")
    with route_right:
        destination = st.text_input("To", "Jaipur")

    date_col, night_col, guest_col = st.columns(3)
    with date_col:
        departure_date = st.date_input(
            "Depart", value=date.today() + timedelta(days=14), min_value=date.today()
        )
    with night_col:
        nights = st.number_input("Nights", min_value=1, max_value=60, value=2)
    with guest_col:
        adults = st.number_input("Adults", min_value=1, max_value=9, value=1)

    search_clicked = st.form_submit_button("Search availability", type="primary", use_container_width=True)

return_date = departure_date + timedelta(days=int(nights))
google_query = f"Flights from {origin} to {destination} on {departure_date.isoformat()} through {return_date.isoformat()}"
google_url = "https://www.google.com/travel/flights?" + urlencode({"q": google_query})
booking_url = "https://www.booking.com/searchresults.html?" + urlencode({
    "ss": destination,
    "checkin": departure_date.isoformat(),
    "checkout": return_date.isoformat(),
    "group_adults": int(adults),
    "no_rooms": 1,
    "group_children": 0,
})
current_search = {
    "origin": origin.strip(), "destination": destination.strip(),
    "departure": departure_date.isoformat(), "return": return_date.isoformat(),
    "adults": int(adults),
}

if search_clicked:
    if not origin.strip() or not destination.strip():
        st.error("Enter both a starting city and destination.")
    else:
        results = {"flights": [], "hotels": [], "flight_error": None, "hotel_error": None}
        access_token = os.getenv("DUFFEL_ACCESS_TOKEN", "").strip()
        if access_token:
            client = DuffelClient(access_token)
            with st.spinner("Searching current supplier offers..."):
                try:
                    origin_code = client.resolve_airport_code(origin)
                    destination_code = client.resolve_airport_code(destination)
                    results["flights"] = client.search_flights(
                        origin_code, destination_code, current_search["departure"],
                        current_search["return"], int(adults),
                    )
                except DuffelError as exc:
                    results["flight_error"] = str(exc)
                try:
                    hotels, place = client.search_hotels(
                        destination, current_search["departure"], current_search["return"],
                        int(adults),
                    )
                    results["hotels"] = hotels
                    results["place"] = place
                except DuffelError as exc:
                    results["hotel_error"] = str(exc)
        else:
            results["setup_message"] = "In-app live prices are optional. Add a Duffel access token to .env; or use the web search links below."
        st.session_state.search_results = results
        st.session_state.search_details = current_search

st.subheader("Book on the web")
flight_col, hotel_col = st.columns(2)
with flight_col:
    st.link_button("Search flights ↗", google_url, use_container_width=True)
with hotel_col:
    st.link_button("Search hotels ↗", booking_url, use_container_width=True)
st.caption("These links open live supplier searches for your dates. Confirm the final price and terms on the booking site.")

stored_search = st.session_state.get("search_details")
results = st.session_state.get("search_results")
if stored_search == current_search and results:
    st.divider()
    st.subheader("Search results")
    if results.get("setup_message"):
        st.info(results["setup_message"])
        with st.expander("Set up in-app live quotes"):
            st.markdown(
                "1. Create a Duffel account and add an access token to the project `.env` file as `DUFFEL_ACCESS_TOKEN=...`.\n"
                "2. Request Duffel Stays access to enable hotel quotes.\n"
                "3. Restart Streamlit and search again."
            )
            st.markdown("[Flight API setup](https://duffel.com/docs/guides/getting-started-with-flights) · [Stays setup](https://duffel.com/docs/guides/getting-started-with-stays)")
    else:
        st.caption("Supplier prices are shown in the returned currency and can change before checkout.")
        flights_tab, hotels_tab = st.tabs([
            f"Flights ({len(results.get('flights', []))})",
            f"Stays ({len(results.get('hotels', []))})",
        ])
        with flights_tab:
            if results.get("flight_error"):
                st.warning(results["flight_error"])
            elif not results.get("flights"):
                st.info("No flight offers found for this search. Try different dates or use the web search link above.")
            for offer in results.get("flights", [])[:8]:
                owner = offer.get("owner", {}).get("name", "Airline")
                price = f"{offer.get('total_amount', '—')} {offer.get('total_currency', '')}"
                with st.container(border=True):
                    st.markdown(f"**{owner}**　 ·　 **{price}**")
                    for slice_item in offer.get("slices", []):
                        for segment in slice_item.get("segments", []):
                            carrier = segment.get("operating_carrier", {}).get("name", owner)
                            number = segment.get("marketing_carrier_flight_number", "")
                            from_code = segment.get("origin", {}).get("iata_code", "?")
                            to_code = segment.get("destination", {}).get("iata_code", "?")
                            depart = segment.get("departing_at", "")
                            st.caption(f"{carrier} {number} · {from_code} → {to_code} · {depart}")
                    if offer.get("expires_at"):
                        st.caption(f"Offer valid until {offer['expires_at']}")
        with hotels_tab:
            if results.get("hotel_error"):
                st.warning(results["hotel_error"])
            elif not results.get("hotels"):
                st.info("No stays found for these dates. Try another destination or use the web search link above.")
            place = results.get("place") or {}
            if place:
                st.caption(f"Search area: {place.get('name', destination)} (10 km radius)")
            for result in results.get("hotels", [])[:8]:
                property_info = result.get("accommodation", {})
                price = f"{result.get('cheapest_rate_total_amount', '—')} {result.get('cheapest_rate_currency', '')}"
                with st.container(border=True):
                    st.markdown(f"**{property_info.get('name', 'Stay')}**　 ·　 **{price}**")
                    rating = property_info.get("review_score")
                    if rating is not None:
                        st.caption(f"Guest rating: {rating}/10")
                    if result.get("expires_at"):
                        st.caption(f"Rate valid until {result['expires_at']}")
        st.caption("Duffel quotes are for comparison. Use the booking links above to recheck availability and complete checkout; this app does not collect payment or place bookings.")
elif stored_search and stored_search != current_search:
    st.info("Search details changed. Select **Search availability** to refresh results.")

with st.expander("Build a sample itinerary"):
    st.caption("This uses illustrative catalogue prices and is separate from the live booking searches above.")
    budget = st.number_input("Sample trip budget (INR)", min_value=1000, value=25000, step=1000)
    interests = st.multiselect(
        "Interests", ["culture", "food", "history", "nature", "adventure", "shopping"],
        default=["culture", "food", "history"], key="sample_interests",
    )
    if st.button("Create sample itinerary"):
        duration_days = max((return_date - departure_date).days + 1, 1)
        try:
            st.session_state.sample_itinerary = asyncio.run(
                create_plan(origin, destination, duration_days, float(budget), interests)
            )
        except Exception as exc:
            st.error(f"Could not create a sample itinerary: {exc}")
    sample_state = st.session_state.get("sample_itinerary")
    if sample_state:
        st.markdown(render_itinerary(sample_state))
        st.download_button(
            "Download itinerary",
            render_itinerary(sample_state),
            file_name=f"{destination.lower().replace(' ', '-')}-itinerary.md",
            mime="text/markdown",
        )
