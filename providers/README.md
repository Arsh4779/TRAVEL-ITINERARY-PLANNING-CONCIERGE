# Supplier integrations

The included catalogue is deliberately a demo dataset. Do not represent it as live availability.

Recommended production adapter contracts:

- `FlightProvider.search(origin, destination, depart_date, return_date, passengers)`
- `HotelProvider.search(destination, check_in, check_out, guests, max_total)`
- `ActivityProvider.search(destination, date, interests, party_size)`

Each adapter should return normalized records with supplier name, deep link, currency, total price, timestamp, and availability status. Keep provider-specific API keys in environment variables or a secrets manager. Revalidate quotes at checkout.

Potential suppliers include Amadeus Self-Service / Enterprise, Duffel, hotel channel managers, and destination activity providers. Check each supplier's current API access, commercial terms, geographic coverage, and rate limits before integration.

## Duffel live quote search

The app includes an optional server-side Duffel search adapter in `duffel.py`. Configure `DUFFEL_ACCESS_TOKEN` in the project `.env` file to enable current flight and hotel search offers. Flight searches use IATA city/airport codes; hotel searches resolve the destination through Duffel Places and search within 10 km of the matched coordinates. Confirm the matched hotel-search area before relying on the result.

The app uses the Windows system certificate store for HTTPS verification. If your network intercepts HTTPS and its root CA is not trusted by Windows, install the approved root CA or set `REQUESTS_CA_BUNDLE` to the PEM bundle supplied by your network administrator. Do not disable TLS certificate verification.

Duffel Stays requires separate account access. The adapter intentionally stops at search results. A real booking flow needs fresh quote repricing, passenger/guest data, payment handling, supplier disclosures, and order-status handling. Duffel recommends refreshing flight offers before booking because prices and availability can change. Do not add card or passport data to logs or the shared trip snapshot.

Without Duffel credentials, the app still opens date-specific Google Flights and Booking.com search pages. Those are supplier search pages and reprice availability during checkout; they are not affiliate deep links to a particular offer.
