"""Small server-side read-only search adapter for Duffel's current APIs."""

from __future__ import annotations

import requests
import os
from pathlib import Path


class DuffelError(RuntimeError):
    pass


class DuffelClient:
    BASE_URL = "https://api.duffel.com"

    def __init__(self, access_token: str):
        if not access_token or not access_token.strip():
            raise DuffelError("Set DUFFEL_ACCESS_TOKEN in your .env file first.")
        self.access_token = access_token.strip()

    def _request(self, method: str, path: str, *, params=None, payload=None):
        ca_bundle = os.getenv("REQUESTS_CA_BUNDLE") or os.getenv("CURL_CA_BUNDLE")
        if ca_bundle and not Path(ca_bundle).is_file():
            raise DuffelError(
                "REQUESTS_CA_BUNDLE points to a file that does not exist. "
                "Remove that setting from .env or replace it with the actual trusted CA PEM file."
            )
        try:
            response = requests.request(
                method,
                f"{self.BASE_URL}{path}",
                params=params,
                json=payload,
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "Duffel-Version": "v2",
                    "Authorization": f"Bearer {self.access_token}",
                },
                timeout=(8, 45),
            )
        except requests.RequestException as exc:
            if isinstance(exc, requests.exceptions.SSLError):
                raise DuffelError(
                    "TLS certificate verification failed. Install your network's trusted "
                    "root CA in Windows, or set REQUESTS_CA_BUNDLE to its PEM file. "
                    "Certificate verification is enabled."
                ) from exc
            raise DuffelError(f"Could not reach Duffel: {exc}") from exc

        if not response.ok:
            try:
                error_data = response.json().get("errors", [])
                error = error_data[0]
                message = (
                    error.get("message")
                    or error.get("title")
                    or error.get("code")
                    or error.get("type")
                )
            except (ValueError, AttributeError, IndexError):
                message = None
            raise DuffelError(message or f"Duffel returned HTTP {response.status_code}.")
        try:
            return response.json().get("data", {})
        except ValueError as exc:
            raise DuffelError("Duffel returned an unreadable response.") from exc

    def search_flights(
        self, origin: str, destination: str, departure_date: str,
        return_date: str, adults: int,
    ) -> list[dict]:
        slices = [{
            "origin": origin.upper().strip(),
            "destination": destination.upper().strip(),
            "departure_date": departure_date,
        }]
        if return_date:
            slices.append({
                "origin": destination.upper().strip(),
                "destination": origin.upper().strip(),
                "departure_date": return_date,
            })
        data = self._request(
            "POST",
            "/air/offer_requests",
            params={"return_offers": "true", "supplier_timeout": "20000"},
            payload={"data": {
                "slices": slices,
                "passengers": [{"type": "adult"} for _ in range(adults)],
                "cabin_class": "economy",
            }},
        )
        offers = data.get("offers", [])
        return sorted(offers, key=lambda item: float(item.get("total_amount", "inf")))

    def resolve_hotel_area(self, query: str) -> dict:
        data = self._request(
            "GET", "/places/suggestions", params={"query": query.strip()}
        )
        places = data if isinstance(data, list) else data.get("places", [])
        # Prefer a city result. Some city records have no coordinates, so fall back
        # to one of the airports attached to that city and search nearby.
        cities = [place for place in places if place.get("type") == "city"]
        candidates = cities + [place for place in places if place.get("type") == "airport"]
        for place in candidates:
            if place.get("latitude") is not None and place.get("longitude") is not None:
                return place
            for airport in place.get("airports", []):
                if airport.get("latitude") is not None and airport.get("longitude") is not None:
                    return airport
        raise DuffelError(f"Could not find coordinates for '{query}'. Try a more specific city name.")

    def resolve_airport_code(self, query: str) -> str:
        data = self._request(
            "GET", "/places/suggestions", params={"query": query.strip()}
        )
        places = data if isinstance(data, list) else data.get("places", [])
        if not places:
            raise DuffelError(f"Could not find an airport or city for '{query}'.")
        # Prefer a city when the query matches a city; otherwise use the first
        # airport result. Duffel accepts either IATA city codes or airport codes.
        city = next((p for p in places if p.get("type") == "city" and p.get("iata_code")), None)
        place = city or next((p for p in places if p.get("iata_code")), None)
        if not place:
            raise DuffelError(f"Could not resolve an IATA code for '{query}'.")
        return place["iata_code"]

    def search_hotels(
        self, destination: str, check_in: str, check_out: str,
        adults: int, rooms: int = 1,
    ) -> tuple[list[dict], dict]:
        place = self.resolve_hotel_area(destination)
        data = self._request(
            "POST",
            "/stays/search",
            payload={"data": {
                "location": {
                    "radius": 10,
                    "geographic_coordinates": {
                        "latitude": place["latitude"],
                        "longitude": place["longitude"],
                    },
                },
                "check_in_date": check_in,
                "check_out_date": check_out,
                "guests": [{"type": "adult"} for _ in range(adults)],
                "rooms": rooms,
                "accommodation_type_includes": ["hotel", "apartment"],
            }},
        )
        results = data.get("results", [])
        results.sort(key=lambda item: float(item.get("cheapest_rate_total_amount", "inf")))
        return results, place
