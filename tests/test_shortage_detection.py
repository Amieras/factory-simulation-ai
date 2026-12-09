import copy
from planner.client import FactoryClient
from planner.materials import build_purchase_recommendations

client = FactoryClient()

original_briefing = client.get_briefing()
original_master = client.get_master()

briefing = copy.deepcopy(original_briefing)
master = copy.deepcopy(original_master)

# Simulate zero stock and no available suppliers
material = "PCB-A"
briefing["stock"][material] = 0
master["materials"][material]["supplier_options"] = []

recommendations = build_purchase_recommendations(briefing, master)

print("\nNEGATIVE PROCUREMENT TEST")
print("--------------------------")
print("Material:", material)
print("Original stock:", original_briefing["stock"][material])
print("Test stock:", briefing["stock"][material])
print("Available suppliers:", master["materials"][material]["supplier_options"])

material_recommendations = [
    r for r in recommendations if r["material"] == material
]

for item in material_recommendations:
    print("\nRecommendation:", item)

failure_detected = any(
    item["status"] == "No supplier available"
    and item["quantity_to_order"] == 0
    for item in material_recommendations
)

if failure_detected:
    print("\nPASS: Procurement failure correctly detected.")
else:
    print("\nFAIL: Expected procurement failure was not detected.")
    raise SystemExit(1)

print("Original simulator data remains unchanged.")
print("DRY RUN ONLY — NO PURCHASES SUBMITTED")
