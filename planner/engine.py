
from planner.client import FactoryClient
from planner.message_parser import parse_inbox
from planner.production import build_production_plan
from planner.materials import build_purchase_recommendations


def consolidate_purchases(recommendations):
    """Combine purchases with identical supplier and delivery conditions."""
    grouped = {}

    for item in recommendations:
        qty = item["quantity_to_order"]
        supplier = item["supplier"]

        if qty <= 0 or not supplier:
            continue

        key = (
            item["material"],
            supplier,
            item["expedite"]
        )

        if key not in grouped:
            grouped[key] = {
                "material": item["material"],
                "supplier": supplier,
                "qty": 0,
                "expedite": item["expedite"]
            }

        grouped[key]["qty"] += qty

    return list(grouped.values())


def identify_procurement_alerts(recommendations):
    """Identify material shortages that procurement cannot resolve."""
    alerts = []

    for item in recommendations:
        status = item["status"]

        if status == "No supplier available":
            alerts.append({
                "severity": "critical",
                "material": item["material"],
                "due_day": item["due_day"],
                "shortage": item["shortage"],
                "status": status,
                "message": (
                    f"No supplier available for {item['material']}. "
                    f"Shortage: {item['shortage']} units."
                ),
                "action_required": "Human intervention required."
            })

        elif status == "Cannot arrive by due date":
            alerts.append({
                "severity": "critical",
                "material": item["material"],
                "due_day": item["due_day"],
                "shortage": item["shortage"],
                "status": status,
                "message": (
                    f"{item['material']} cannot arrive by due day "
                    f"{item['due_day']}. "
                    f"Shortage: {item['shortage']} units."
                ),
                "action_required": "Review production schedule or sourcing."
            })

    return alerts


class FactoryDecisionEngine:

    def __init__(self, client=None):
        self.client = client or FactoryClient()

    def run(self):
        briefing = self.client.get_briefing()
        master = self.client.get_master()

        # 1. Parse incoming factory messages.
        inbox = briefing.get("inbox", [])
        parsed_messages = parse_inbox(inbox)

        review_messages = [
            message for message in parsed_messages
            if message["review_required"]
        ]

        message_review_needed = len(review_messages) > 0

        # 2. Build production plan.
        production_plan = build_production_plan(
            briefing, master
        )

        # 3. Build purchase recommendations.
        purchase_recommendations = build_purchase_recommendations(
            briefing, master
        )

        # 4. Identify unresolved procurement problems.
        procurement_alerts = identify_procurement_alerts(
            purchase_recommendations
        )

        procurement_review_needed = len(procurement_alerts) > 0

        human_review_needed = (
            message_review_needed or procurement_review_needed
        )

        purchases = consolidate_purchases(
            purchase_recommendations
        )

        # 5. Validate production plan (dry-run only).
        production_result = self.client.dry_run(
            production_plan
        )

        # 6. Validate purchase plan (dry-run only).
        purchase_plan = {
            "day": briefing["day"],
            "runs": [],
            "purchases": purchases,
            "overtime": {}
        }

        purchase_result = self.client.dry_run(
            purchase_plan
        )

        # 7. Return decision report.
        return {
            "day": briefing["day"],

            "summary": {
                "open_orders": len(briefing.get("orders", [])),
                "incoming_messages": len(inbox),
                "production_runs": len(production_plan["runs"]),
                "purchase_recommendations": len(purchase_recommendations),
                "purchase_lines": len(purchases),
                "messages_requiring_review": len(review_messages),
                "procurement_alerts": len(procurement_alerts),
                "message_review_needed": message_review_needed,
                "procurement_review_needed": procurement_review_needed,
                "human_review_needed": human_review_needed
            },

            "messages": parsed_messages,

            "production": {
                "plan": production_plan,
                "dry_run": production_result,
                "human_review_required": human_review_needed
            },

            "materials": {
                "recommendations": purchase_recommendations,
                "purchase_plan": purchase_plan,
                "dry_run": purchase_result,
                "procurement_alerts": procurement_alerts,
                "human_review_required": human_review_needed
            },

            "human_review_required": review_messages,

            "safety": {
                "dry_run_only": True,
                "production_submitted": False,
                "purchases_submitted": False,
                "automatic_execution_allowed": False
            }
        }


if __name__ == "__main__":
    import json

    engine = FactoryDecisionEngine()
    report = engine.run()

    print(json.dumps(report, indent=2, default=str))
