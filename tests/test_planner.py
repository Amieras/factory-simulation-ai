from planner.client import FactoryClient
from planner.production import build_production_plan

client = FactoryClient()

briefing = client.get_briefing()
master = client.get_master()

plan = build_production_plan(briefing, master)

print("\nPRODUCTION PLAN")
print("Planning day:", plan["day"])
print("Number of proposed runs:", len(plan["runs"]))

print("\nFirst 10 proposed runs:")
for run in plan["runs"][:10]:
    print(run)

print("\nSIMULATOR DRY RUN")
result = client.dry_run(plan)

print("Day evaluated:", result.get("day"))
print("Warnings:", result.get("warnings", []))

print("\nRUN RESULTS")
for run in result.get("runs", []):
    if run["done"] > 0 or run["limited_by"]:
        print(
            run["order"],
            run["station"],
            "| requested:", run["requested"],
            "| completed:", run["done"],
            "| limited by:", run["limited_by"],
        )

print("\nSTATION CAPACITY")
for station, data in result.get("capacity_used", {}).items():
    print(
        station,
        "| used:", data["used"],
        "| capacity:", data["capacity"],
    )

print("\nDRY RUN COMPLETE — no production was submitted.")
