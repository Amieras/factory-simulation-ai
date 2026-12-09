from planner.client import FactoryClient
from planner.message_parser import parse_inbox


client = FactoryClient()

print("\n1. Testing simulator connection...")
print(client.health())

print("\n2. Reading factory master data...")
master = client.get_master()
print("Stations:", list(master["stations"].keys()))
print("Products:", len(master["products"]))
print("Materials:", len(master["materials"]))

print("\n3. Reading current factory briefing...")
briefing = client.get_briefing()
print("Current day:", briefing["day"])
print("Open orders:", len(briefing["orders"]))
print("Inbox messages:", len(briefing["inbox"]))

print("\n4. Parsing inbox messages...")
parsed = parse_inbox(briefing["inbox"])

for item in parsed:
    print(
        item["message_id"],
        "|",
        item["event_type"],
        "|",
        item["confidence"],
        "|",
        item["original_text"]
    )

print("\nConnection and parser test completed.")
