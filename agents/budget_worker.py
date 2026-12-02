from .base import FrameworkAgent
from decimal import InvalidOperation
from trip_state import money

class BudgetWorker(FrameworkAgent):
    def __init__(self):
        super().__init__(
            "BudgetWorker",
            "You are a strict financial controller. Reject any item that exceeds the remaining budget. Never permit a negative balance."
        )

    @staticmethod
    def try_add(state, item):
        try:
            cost = money(item["cost"])
        except (KeyError, TypeError, ValueError, InvalidOperation):
            reason = "Cost must be a finite monetary amount."
            state.rejected_items.append({**dict(item), "rejection_reason": reason})
            return {"approved": False, "reason": reason}
        if cost < 0:
            reason = "Negative costs are not allowed."
            state.rejected_items.append({**dict(item), "rejection_reason": reason})
            decision = {"approved": False, "reason": reason}
        elif cost <= money(state.remaining_budget):
            committed = dict(item)
            committed["cost"] = float(cost)
            state.chosen_items.append(committed)
            decision = {
                "approved": True,
                "reason": f'Approved. Remaining budget: ₹{state.remaining_budget:,.2f}'
            }
        else:
            reason = f'Over budget by ₹{float(cost - money(state.remaining_budget)):,.2f}.'
            state.rejected_items.append({**dict(item), "rejection_reason": reason})
            decision = {
                "approved": False,
                "reason": reason
            }
        return decision
