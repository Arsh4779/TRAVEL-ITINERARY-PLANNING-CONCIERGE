from collections import defaultdict

def render_itinerary(state):
    by_day = defaultdict(list)
    for item in state.chosen_items:
        by_day[int(item.get("day", 1))].append(item)

    lines = [
        f"# Trip itinerary: {state.origin} → {state.destination}",
        f"**Duration:** {state.days} days | **Budget:** ₹{state.budget:,.2f}",
        "",
        "> Demo catalogue only: sample prices, not live quotes or confirmed availability.",
        "",
    ]
    if state.missing_requirements:
        lines += ["**Plan incomplete:** no affordable option found for " + ", ".join(state.missing_requirements) + ".", ""]
    for day in range(1, state.days + 1):
        lines.append(f"## Day {day}")
        items = by_day.get(day, [])
        if not items:
            lines.append("- No activities selected; keep this day flexible.")
        for item in items:
            lines.append(
                f'- **{item["name"]}** — ₹{item["cost"]:,.2f} '
                f'({item.get("details", "")})'
            )
        lines.append("")
    lines += [
        "## Budget summary",
        f"- Approved items: ₹{state.spent:,.2f}",
        f"- Remaining: ₹{state.remaining_budget:,.2f}",
        f"- Total budget: ₹{state.budget:,.2f}",
        f"- Rejected over-budget proposals: {len(state.rejected_items)}",
    ]
    return "\n".join(lines)
