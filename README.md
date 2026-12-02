# Travel Itinerary Planning Concierge

A Python multi-agent travel-planning application built with **Microsoft Agent Framework**. It uses a manager–worker delegation architecture and shared trip state. The Budget Worker is the mandatory gatekeeper: every flight, hotel, and activity must pass a budget check before it can enter the trip.

## Features

- Planner Manager interprets the trip request and delegates work.
- Flight Worker compares flight candidates.
- Hotel Worker finds accommodation candidates.
- Activity Worker creates interest-based daily plans.
- Budget Worker approves/rejects every proposed cost addition.
- Shared in-memory trip state tracks selected items and remaining budget.
- Streamlit UI and command-line entry point.
- Interactive flight and hotel alternatives, activity selection, live budget recalculation, and Markdown/CSV exports.
- Date-specific web search links for Google Flights and Booking.com.
- Optional live flight and hotel quote search through Duffel (requires a Duffel access token; Stays access is separately enabled).
- Works in **demo mode without an API key** using clearly-labelled sample catalogue data.
- Optional Microsoft Agent Framework + OpenAI model integration for specialist reasoning.
- Tests for the budget gate.

> **Important data note:** Demo catalogue prices and availability are illustrative, not live quotes. This project does not purchase or reserve travel. For real deployment, connect verified flight, hotel, and attraction suppliers (see `providers/README.md`) and re-check prices/availability at checkout.

## Architecture

```text
User request
    |
    v
Planner Manager
    |--------------------|----------------------|
    v                    v                      v
Flight Worker        Hotel Worker          Activity Worker
    |                    |                      |
    +--------------------+----------------------+
                         |
                  proposed selections
                         |
                         v
                   Budget Worker
              (approve/reject each item)
                         |
                         v
                 Shared TripState
             (budget, remaining, choices)
                         |
                         v
             Day-by-day itinerary output
```

The manager delegates to specialist workers. Workers only propose options; they cannot directly modify the trip total. `BudgetWorker.try_add()` is the only method that commits a priced item.

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Python 3.11+ is recommended. Add `OPENAI_API_KEY` to `.env` to enable framework-backed reasoning. Without it, the application runs in deterministic demo mode.

To show live API quotes in the app, add `DUFFEL_ACCESS_TOKEN` to `.env`. The same search panel always provides Google Flights and Booking.com links for live web results and booking. Duffel search is read-only in this app; it does not create reservations or process payments. Duffel Stays must be enabled for your account. Test tokens return test data, not bookable live offers.

## Run

```powershell
python -m streamlit run app.py
```

Or use the CLI:

```powershell
python main.py --origin "Delhi" --destination "Jaipur" --days 3 --budget 25000 --interests culture food history
```

Run the test suite with `python -m pytest -q`. Trip inputs require non-blank origin and destination, a positive whole number of days, and a finite positive budget. Costs are checked at two-decimal currency precision. If no flight or hotel option fits the budget, the result is marked incomplete in the UI and itinerary output.

## How the budget gate works

1. The manager creates a `TripState` with the user's total budget.
2. Each worker proposes one or more priced candidates.
3. The manager submits every candidate to `BudgetWorker.try_add()`.
4. The budget worker checks `cost <= remaining_budget`.
5. Only approved candidates are appended to `chosen_items`; rejected items do not change state.
6. The final itinerary is generated from approved items only.

The budget is a hard cap. The planner reserves no money silently and does not allow negative remaining budget.

## Project structure

```text
travel_itinerary_concierge/
├── agents/
│   ├── __init__.py
│   ├── base.py
│   ├── planner_manager.py
│   ├── flight_worker.py
│   ├── hotel_worker.py
│   ├── activity_worker.py
│   └── budget_worker.py
├── data/
│   └── demo_catalog.py
├── providers/
│   └── README.md
├── tests/
│   └── test_budget.py
├── trip_state.py
├── itinerary.py
├── main.py
├── app.py
├── requirements.txt
└── .env.example
```

## Framework integration

When `OPENAI_API_KEY` is configured, each agent is instantiated as a Microsoft Agent Framework `Agent` backed by `OpenAIChatClient`. Each specialist receives a role-specific instruction and is invoked for a concise planning/review step. The deterministic Python workflow remains responsible for supplier data, arithmetic, state changes, and budget enforcement; model output can never bypass the budget gate.

Microsoft Agent Framework documentation:
- https://learn.microsoft.com/en-us/agent-framework/overview
- https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/

## Production hardening checklist

- Replace demo catalogues with supplier APIs and verified inventory.
- Add currency conversion and taxes/fees from supplier responses.
- Persist trip state in PostgreSQL/Redis instead of process memory.
- Add authentication, authorization, audit logs, rate limits, and secrets management.
- Add retries, timeouts, observability, and supplier error handling.
- Require explicit user confirmation before any external booking or payment.
- Revalidate every quote immediately before checkout.
