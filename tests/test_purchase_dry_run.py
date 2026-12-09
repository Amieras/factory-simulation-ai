import json
from collections import defaultdict

from planner.client import FactoryClient
from planner.materials import build_purchase_recommendations
from planner.engine import consolidate_purchases

client = FactoryClient()

briefing = client.get_briefing()
master = client.get_master()

recommendations = build_purchase_recommendations(briefing, master)

purchases = consolidate_purchases(recommendations)

print("\nPURCHASE SUMMARY")
print("Total recommendations:", len(recommendations))
print("Purchase lines:", len(purchases))
print("Unique materials:", len(set(p["material"] for p in purchases)))
print("Expedited lines:", sum(p["expedite"] for p in purchases))
print("Total units:", sum(p["qty"] for p in purchases))

# Group proposed quantities by material
by_material = defaultdict(int)
for purchase in purchases:
    by_material[purchase["material"]] += purchase["qty"]

print("\nQUANTITY BY MATERIAL")
for material, qty in sorted(by_material.items()):
    print(f"{material}: {qty}")

# Send to simulator in DRY-RUN mode only
plan = {
    "day": briefing["day"],
    "runs": [],
    "purchases": purchases,
    "overtime": {},
}

print("\nRUNNING SIMULATOR DRY RUN...")
result = client.dry_run(plan)

print("\nDRY-RUN WARNINGS")
print(json.dumps(result.get("warnings", []), indent=2))

print("\nSIMULATOR PURCHASE VALIDATION")
print(json.dumps(result.get("purchases", []), indent=2))

print("\nDRY RUN COMPLETED — NO PURCHASES SUBMITTED")
