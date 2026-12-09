
import math


def round_purchase_qty(shortage, supplier):
    """Round purchase quantity up to supplier MOQ and order multiple."""
    if shortage <= 0:
        return 0

    moq = supplier["moq"]
    multiple = supplier["order_multiple"]

    if moq <= 0 or multiple <= 0:
        raise ValueError("Supplier MOQ and order_multiple must be positive.")

    quantity = max(shortage, moq)

    return math.ceil(quantity / multiple) * multiple


def supplier_cost_key(supplier, material_info):
    """Return a deterministic supplier cost comparison key."""
    effective_cost = (
        material_info["unit_cost"] * supplier["price_factor"]
    )

    return (
        effective_cost,
        supplier["lead_days"],
        supplier["supplier"],
    )


def build_purchase_recommendations(briefing, master):
    day = briefing["day"]
    stock = briefing["stock"]
    orders = briefing["orders"]
    open_pos = briefing["purchase_orders"]

    expedite_days = master["expedite"]["lead_days"]
    requirements = {}

    # Calculate material demand grouped by material and due date.
    for order in orders:
        product = master["products"].get(order["product"])

        if product is None:
            continue

        target = math.ceil(order["qty"] * 1.15)
        wip = order.get("wip", {})

        for item in product["bom"]:
            material = item["material"]
            station = item["station"]

            remaining = max(
                0,
                target - wip.get(station, 0)
            )

            if remaining == 0:
                continue

            required_qty = math.ceil(
                remaining * item["qty"]
            )

            requirements.setdefault(material, {})

            due_day = order["due"]

            requirements[material][due_day] = (
                requirements[material].get(due_day, 0)
                + required_qty
            )

    recommendations = []

    # Evaluate each material independently.
    for material, demand_by_due in requirements.items():

        material_info = master["materials"].get(material)

        if material_info is None:
            continue

        options = material_info.get("supplier_options", [])
        available_stock = stock.get(material, 0)

        # Existing purchase orders for this material.
        incoming = [
            {
                "arrival": po["promised_arrival"],
                "qty": po["qty"],
            }
            for po in open_pos
            if po["material"] == material
        ]

        cumulative_demand = 0

        for due_day in sorted(demand_by_due):

            cumulative_demand += demand_by_due[due_day]

            incoming_by_due = sum(
                po["qty"]
                for po in incoming
                if po["arrival"] <= due_day
            )

            available = available_stock + incoming_by_due

            shortage = max(
                0,
                cumulative_demand - available
            )

            if shortage <= 0:
                continue

            # No supplier available.
            if not options:
                recommendations.append({
                    "material": material,
                    "due_day": due_day,
                    "shortage": shortage,
                    "quantity_to_order": 0,
                    "supplier": None,
                    "expedite": False,
                    "estimated_arrival_day": None,
                    "status": "No supplier available",
                })
                continue

            days_available = due_day - day

            # First preference: normal delivery.
            normal_options = [
                option
                for option in options
                if option["lead_days"] <= days_available
            ]

            if normal_options:

                supplier = min(
                    normal_options,
                    key=lambda option: supplier_cost_key(
                        option,
                        material_info
                    )
                )

                expedite = False
                arrival_day = day + supplier["lead_days"]

            # Second preference: expedited delivery.
            elif expedite_days <= days_available:

                supplier = min(
                    options,
                    key=lambda option: supplier_cost_key(
                        option,
                        material_info
                    )
                )

                expedite = True
                arrival_day = day + expedite_days

            # Neither normal nor expedited delivery can meet the due date.
            else:
                recommendations.append({
                    "material": material,
                    "due_day": due_day,
                    "shortage": shortage,
                    "quantity_to_order": 0,
                    "supplier": None,
                    "expedite": False,
                    "estimated_arrival_day": None,
                    "status": "Cannot arrive by due date",
                })
                continue

            quantity = round_purchase_qty(
                shortage,
                supplier
            )

            recommendations.append({
                "material": material,
                "due_day": due_day,
                "shortage": shortage,
                "quantity_to_order": quantity,
                "supplier": supplier["supplier"],
                "expedite": expedite,
                "estimated_arrival_day": arrival_day,
                "status": (
                    "Expedited delivery"
                    if expedite
                    else "Normal delivery"
                ),
            })

            # Include planned incoming purchases when evaluating
            # subsequent due dates.
            incoming.append({
                "arrival": arrival_day,
                "qty": quantity,
            })

    return sorted(
        recommendations,
        key=lambda item: (
            item["due_day"],
            item["material"]
        )
    )
