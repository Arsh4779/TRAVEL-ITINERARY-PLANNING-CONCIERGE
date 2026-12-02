from .base import FrameworkAgent
from .flight_worker import FlightWorker
from .hotel_worker import HotelWorker
from .activity_worker import ActivityWorker
from .budget_worker import BudgetWorker
from trip_state import TripState

class PlannerManager(FrameworkAgent):
    """Coordinates specialist workers and owns the delegation sequence."""
    def __init__(self):
        super().__init__(
            "PlannerManager",
            "You are the trip planning manager. Delegate flight, hotel, and activity research to specialist workers. The Budget Worker is the mandatory gate for every selection."
        )
        self.flight_worker = FlightWorker()
        self.hotel_worker = HotelWorker()
        self.activity_worker = ActivityWorker()
        self.budget_worker = BudgetWorker()

    async def plan(self, state: TripState):
        # Manager -> Flight Worker -> Budget Worker
        flight_options = self.flight_worker.find_options(state)
        state.proposed_options["flight"] = flight_options
        await self.flight_worker.review(
            f"Compare these flight candidates for {state.origin} to {state.destination}: {flight_options}. "
            "Recommend the best value option; do not invent fares."
        )
        await self._select_best_affordable(state, flight_options)

        # Manager -> Hotel Worker -> Budget Worker
        hotel_options = self.hotel_worker.find_options(state)
        state.proposed_options["hotel"] = hotel_options
        await self.hotel_worker.review(
            f"Compare these hotel candidates for {state.days} days in {state.destination}: {hotel_options}. "
            "Recommend the best value option; do not invent availability."
        )
        await self._select_best_affordable(state, hotel_options)

        # Manager -> Activity Worker -> Budget Worker (each activity separately)
        activities = self.activity_worker.propose(state)
        state.proposed_options["activity"] = activities
        await self.activity_worker.review(
            f"Review these activities against interests {state.interests}: {activities}. "
            "Suggest whether the schedule has variety; do not invent prices."
        )
        for activity in activities:
            await self.budget_worker.review(
                f"Evaluate whether this proposed item should be considered: {activity}. "
                f"Current shared trip state: {state.snapshot()}. The deterministic budget gate makes the final decision."
            )
            self.budget_worker.try_add(state, activity)

        # Framework-backed manager review is advisory only. It cannot mutate state.
        await self.review(
            "Review this completed trip snapshot for obvious gaps. "
            f"Trip state: {state.snapshot()}. "
            "Return concise suggestions only; do not invent prices."
        )
        return state

    async def _select_best_affordable(self, state, options):
        # Try cheapest first; every proposed choice must pass the Budget Worker.
        for option in options:
            await self.budget_worker.review(
                f"Assess this proposed cost against the current shared state: {option}; {state.snapshot()}. "
                "The deterministic budget gate makes the final decision."
            )
            decision = self.budget_worker.try_add(state, option)
            if decision["approved"]:
                return option
        category = options[0]["type"] if options else "required item"
        state.missing_requirements.append(category)
        return None
