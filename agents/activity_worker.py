from .base import FrameworkAgent
from data.demo_catalog import ACTIVITIES

class ActivityWorker(FrameworkAgent):
    def __init__(self):
        super().__init__(
            "ActivityWorker",
            "You are a destination activity specialist. Suggest varied, interest-aligned activities and spread them across the trip."
        )

    def propose(self, state):
        interests = [x.lower().strip() for x in state.interests]
        selected = []
        for interest in interests:
            for name, cost, details in ACTIVITIES.get(interest, []):
                selected.append((name, cost, details))
        if not selected:
            selected = [("Local city highlights", 400, "General sightseeing experience")]
        # At most two activities per day, distributed across the trip.
        selected = selected[: state.days * 2]
        proposals = []
        for idx, (name, cost, details) in enumerate(selected):
            day = min(idx // 2 + 1, state.days)
            proposals.append({
                "id": f"A{idx+1}", "type": "activity", "name": name,
                "cost": cost, "day": day, "details": details
            })
        return proposals
