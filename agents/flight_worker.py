from .base import FrameworkAgent
from data.demo_catalog import FLIGHTS

class FlightWorker(FrameworkAgent):
    def __init__(self):
        super().__init__(
            "FlightWorker",
            "You are a flight research specialist. Compare route, fare, baggage, stops, and flexibility. Never claim demo prices are live."
        )

    def find_options(self, state):
        options = sorted(FLIGHTS, key=lambda x: x["cost"])
        return [
            {
                "id": x["id"], "type": "flight", "name": x["name"],
                "cost": x["cost"], "day": 1,
                "details": f'{state.origin} to {state.destination}, {x["route"]}; {x["details"]}'
            }
            for x in options
        ]
