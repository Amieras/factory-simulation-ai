from planner.client import FactoryClient
from planner.materials import build_purchase_recommendations

client = FactoryClient()

briefing = client.get_briefing()
master = client.get_master()

recommendations = build_purchase_recommendations(briefing, master)

print("\nMATERIAL PURCHASING RECOMMENDATIONS")
print("Current day:", briefing["day"])
print("Recommendations:", len(recommendations))

for item in recommendations:
    print("\nMaterial:", item["material"])
    print("Due day:", item["due_day"])
    print("Shortage:", item["shortage"])
    print("Quantity to order:", item["quantity_to_order"])
    print("Supplier:", item["supplier"])
    print("Expedite:", item["expedite"])
    print("Estimated arrival:", item["estimated_arrival_day"])
    print("Status:", item["status"])

print("\nTEST COMPLETED")
