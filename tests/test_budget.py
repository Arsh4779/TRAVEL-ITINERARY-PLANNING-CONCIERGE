from trip_state import TripState
from agents.budget_worker import BudgetWorker
from agents.planner_manager import PlannerManager
from itinerary import render_itinerary
import asyncio
import math
import pytest

def test_budget_worker_approves_within_budget():
    state = TripState("Delhi", "Jaipur", 2, 1000, ["culture"])
    worker = BudgetWorker()
    result = worker.try_add(state, {"id": "x", "type": "activity", "name": "Test", "cost": 400})
    assert result["approved"] is True
    assert state.remaining_budget == 600

def test_budget_worker_rejects_over_budget():
    state = TripState("Delhi", "Jaipur", 2, 1000, ["culture"])
    worker = BudgetWorker()
    result = worker.try_add(state, {"id": "x", "type": "flight", "name": "Test", "cost": 1200})
    assert result["approved"] is False
    assert state.spent == 0
    assert state.remaining_budget == 1000

def test_budget_never_goes_negative():
    state = TripState("Delhi", "Jaipur", 2, 500, ["food"])
    worker = BudgetWorker()
    worker.try_add(state, {"id": "1", "type": "activity", "name": "A", "cost": 300})
    worker.try_add(state, {"id": "2", "type": "activity", "name": "B", "cost": 300})
    assert state.remaining_budget >= 0

@pytest.mark.parametrize("cost", [math.nan, math.inf, -math.inf, "not-a-number"])
def test_budget_rejects_non_finite_or_invalid_costs(cost):
    state = TripState("Delhi", "Jaipur", 2, 1000, ["culture"])
    result = BudgetWorker().try_add(
        state, {"id": "bad", "type": "activity", "name": "Invalid", "cost": cost}
    )
    assert result["approved"] is False
    assert state.spent == 0
    assert len(state.rejected_items) == 1

def test_budget_uses_cent_precision_for_decisions():
    state = TripState("Delhi", "Jaipur", 2, 0.01, ["culture"])
    worker = BudgetWorker()
    assert worker.try_add(state, {"id": "a", "cost": 0.006})["approved"] is True
    assert state.chosen_items[0]["cost"] == 0.01
    assert worker.try_add(state, {"id": "b", "cost": 0.006})["approved"] is False
    assert state.remaining_budget == 0

@pytest.mark.parametrize("kwargs", [
    {"origin": " ", "destination": "Jaipur"},
    {"origin": "Delhi", "destination": " "},
    {"origin": "Delhi", "destination": "Jaipur", "budget": math.inf},
    {"origin": "Delhi", "destination": "Jaipur", "budget": math.nan},
])
def test_trip_state_rejects_invalid_required_inputs(kwargs):
    args = {"origin": "Delhi", "destination": "Jaipur", "days": 2, "budget": 1000, "interests": []}
    args.update(kwargs)
    with pytest.raises(ValueError):
        TripState(**args)

def test_plan_reports_missing_required_transport_and_stay():
    state = TripState("Delhi", "Jaipur", 2, 100, ["culture"])
    asyncio.run(PlannerManager().plan(state))
    assert state.missing_requirements == ["flight", "hotel"]
    assert "Plan incomplete" in render_itinerary(state)
