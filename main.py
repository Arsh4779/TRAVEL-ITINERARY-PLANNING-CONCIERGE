import argparse
import asyncio
import math
from agents.planner_manager import PlannerManager
from trip_state import TripState
from itinerary import render_itinerary

async def create_plan(origin, destination, days, budget, interests):
    state = TripState(
        origin=origin, destination=destination, days=days,
        budget=budget, interests=interests
    )
    manager = PlannerManager()
    await manager.plan(state)
    return state

def main():
    parser = argparse.ArgumentParser(description="Travel Itinerary Planning Concierge")
    parser.add_argument("--origin", default="Delhi")
    parser.add_argument("--destination", default="Jaipur")
    parser.add_argument("--days", type=int, default=3)
    parser.add_argument("--budget", type=float, default=25000)
    parser.add_argument("--interests", nargs="+", default=["culture", "food", "history"])
    args = parser.parse_args()
    if args.days < 1 or not math.isfinite(args.budget) or args.budget <= 0:
        parser.error("--days must be >= 1 and --budget must be finite and > 0")
    if not args.origin.strip() or not args.destination.strip():
        parser.error("--origin and --destination must not be blank")
    state = asyncio.run(create_plan(
        args.origin, args.destination, args.days, args.budget, args.interests
    ))
    print(render_itinerary(state))

if __name__ == "__main__":
    main()
