from .base import FrameworkAgent
from data.demo_catalog import HOTELS

class HotelWorker(FrameworkAgent):
    def __init__(self):
        super().__init__(
            "HotelWorker",
            "You are a hotel research specialist. Compare location, nightly price, amenities, and total stay cost. Never claim demo inventory is live."
        )

    def find_options(self, state):
        nights = max(state.days - 1, 1)
        options = sorted(HOTELS, key=lambda x: x["cost_per_night"] * nights)
        return [
            {
                "id": x["id"], "type": "hotel", "name": x["name"],
                "cost": x["cost_per_night"] * nights, "day": 1,
                "details": f'{x["details"]}; {nights} night(s) at ₹{x["cost_per_night"]:,}/night'
            }
            for x in options
        ]
