import math
from collections import defaultdict

from planner.client import FactoryClient
from planner.production import build_production_plan
from planner.materials import build_purchase_recommendations


client = FactoryClient()
briefing = client.get_briefing()
master = client.get_master()

production = build_production_plan(briefing, master)
recommendations = build_purchase_recommendations(briefing, master)

errors = []

# --------------------------------------------------
# CHECK 1: Production material consumption vs stock
# --------------------------------------------------

production_usage = defaultdict(float)

for run in production["runs"]:
    order = next(
        (o for o in briefing["orders"] if o["id"] == run["order"]),
        None
    )

    if order is None:
        errors.append(f"Unknown production order: {run['order']}")
        continue

    product = master["products"][order["product"]]

    for item in product["bom"]:
        if item["station"] == run["station"]:
            production_usage[item["material"]] += (
                item["qty"] * run["qty"]
            )

for material, used in production_usage.items():
    available = briefing["stock"].get(material, 0)

    if used > available:
        errors.append(
            f"Production stock shortage: {material}, "
            f"used={used}, stock={available}"
        )

# --------------------------------------------------
# CHECK 2: Independent cumulative material demand
# --------------------------------------------------

demand = defaultdict(lambda: defaultdict(float))

for order in briefing["orders"]:
    product = master["products"].get(order["product"])

    if product is None:
        continue

    target = math.ceil(order["qty"] * 1.15)
    wip = order.get("wip", {})

    for item in product["bom"]:
        remaining = max(
            0,
            target - wip.get(item["station"], 0)
        )

        required = math.ceil(remaining * item["qty"])

        if required:
            demand[item["material"]][order["due"]] += required

# --------------------------------------------------
# CHECK 3: Stock + existing POs + recommendations
# --------------------------------------------------

for material, due_demands in demand.items():
    stock = briefing["stock"].get(material, 0)

    existing_incoming = [
        (po["promised_arrival"], po["qty"])
        for po in briefing["purchase_orders"]
        if po["material"] == material
    ]

    planned_incoming = [
        (r["estimated_arrival_day"], r["quantity_to_order"])
        for r in recommendations
        if r["material"] == material
        and r["quantity_to_order"] > 0
        and r["estimated_arrival_day"] is not None
    ]

    cumulative_demand = 0

    for due_day in sorted(due_demands):
        cumulative_demand += due_demands[due_day]

        existing_supply = sum(
            qty for arrival, qty in existing_incoming
            if arrival <= due_day
        )

        planned_supply = sum(
            qty for arrival, qty in planned_incoming
            if arrival <= due_day
        )

        total_available = stock + existing_supply + planned_supply

        if total_available < cumulative_demand:
            errors.append(
                f"Procurement shortage: {material}, "
                f"due_day={due_day}, "
                f"demand={cumulative_demand}, "
                f"available={total_available}, "
                f"gap={cumulative_demand - total_available}"
            )

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

print("\nPRODUCTION-PROCUREMENT CONSISTENCY CHECK")
print("----------------------------------------")
print("Production runs:", len(production["runs"]))
print("Purchase recommendations:", len(recommendations))
print("Materials checked:", len(demand))

print("\nProduction material usage:")
for material, used in sorted(production_usage.items()):
    print(
        material,
        "| Used:", used,
        "| Stock:", briefing["stock"].get(material, 0)
    )

if errors:
    print("\nCHECK FAILED")
    for error in errors:
        print("-", error)
else:
    print("\nALL CONSISTENCY CHECKS PASSED")

print("\nDRY RUN ONLY — NO PRODUCTION OR PURCHASES SUBMITTED")

if errors:
    raise SystemExit(1)
