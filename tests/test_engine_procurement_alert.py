
import copy

from planner.engine import FactoryDecisionEngine
from planner.client import FactoryClient


class MockFactoryClient:
    def __init__(self, briefing, master):
        self.briefing = briefing
        self.master = master
        self.dry_run_calls = 0

    def get_briefing(self):
        return self.briefing

    def get_master(self):
        return self.master

    def dry_run(self, plan):
        self.dry_run_calls += 1
        return {
            "warnings": [],
            "runs": [],
            "purchases": []
        }


# Read real simulator data without changing it
real_client = FactoryClient()

briefing = copy.deepcopy(real_client.get_briefing())
master = copy.deepcopy(real_client.get_master())

# Create an artificial procurement failure
briefing["stock"]["PCB-A"] = 0
master["materials"]["PCB-A"]["supplier_options"] = []

# Use mock client so no simulator actions are performed
mock_client = MockFactoryClient(briefing, master)

engine = FactoryDecisionEngine(client=mock_client)
report = engine.run()

# Verify procurement alert
alerts = report["materials"]["procurement_alerts"]

pcb_alerts = [
    alert for alert in alerts
    if alert["material"] == "PCB-A"
]

assert pcb_alerts, "PCB-A procurement alert was not generated!"

assert any(
    alert["status"] == "No supplier available"
    for alert in pcb_alerts
), "Expected 'No supplier available' alert."

# Verify human review
assert report["summary"]["procurement_review_needed"] is True
assert report["summary"]["human_review_needed"] is True

# Verify safety
assert report["safety"]["dry_run_only"] is True
assert report["safety"]["production_submitted"] is False
assert report["safety"]["purchases_submitted"] is False
assert report["safety"]["automatic_execution_allowed"] is False

print("PROCUREMENT ALERT TEST PASSED")
print("PCB-A shortage detected.")
print("Human review correctly triggered.")
print("No production or purchases submitted.")
