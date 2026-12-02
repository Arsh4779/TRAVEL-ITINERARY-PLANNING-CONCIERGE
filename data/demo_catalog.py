"""Illustrative sample catalogue. Prices are not live supplier quotes."""

FLIGHTS = [
    {"id": "F1", "name": "Economy Saver (sample)", "route": "round trip", "cost": 6500, "details": "1 stop; cabin baggage"},
    {"id": "F2", "name": "Economy Flex (sample)", "route": "round trip", "cost": 9200, "details": "Non-stop; flexible change policy"},
    {"id": "F3", "name": "Budget Connect (sample)", "route": "round trip", "cost": 4800, "details": "1 stop; basic fare"},
]

HOTELS = [
    {"id": "H1", "name": "Central Budget Stay (sample)", "cost_per_night": 1800, "details": "Budget room; central area"},
    {"id": "H2", "name": "Heritage Comfort Hotel (sample)", "cost_per_night": 2800, "details": "Breakfast included; heritage district"},
    {"id": "H3", "name": "Premium City Hotel (sample)", "cost_per_night": 4200, "details": "Pool; premium location"},
]

ACTIVITIES = {
    "culture": [
        ("City heritage walk", 450, "Guided walk through historic streets"),
        ("Local museum visit", 300, "Museum admission"),
    ],
    "history": [
        ("Fort and palace visit", 650, "Historic fort and palace entry"),
        ("Old town walking tour", 400, "Local history walk"),
    ],
    "food": [
        ("Street-food tasting", 550, "Curated local food trail"),
        ("Regional cooking session", 900, "Hands-on local cuisine experience"),
    ],
    "nature": [
        ("Garden and lake visit", 350, "Relaxed outdoor visit"),
        ("Sunrise viewpoint trip", 500, "Early morning scenic outing"),
    ],
    "adventure": [
        ("Cycling experience", 700, "Guided city cycling"),
        ("Outdoor activity session", 1000, "Beginner-friendly activity"),
    ],
    "shopping": [
        ("Local market exploration", 250, "Browse local crafts and markets"),
        ("Handicraft bazaar visit", 300, "Regional artisan shopping"),
    ],
}
