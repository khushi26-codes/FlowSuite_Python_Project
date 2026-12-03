from django.core.management.base import BaseCommand
from workspace.models import Plan
class Command(BaseCommand):
    help = "Create/update the FlowSuite plan configuration."
    def handle(self, *args, **options):
        plans = [
            ("Free",0,3,2,1000,[]),
            ("Starter",499,10,20,10000,[]),
            ("Professional",999,50,None,100000,["ADVANCED_ANALYTICS"]),
        ]
        for name, price, seats, projects, api, entitlements in plans:
            Plan.objects.update_or_create(name=name, defaults={"price_inr":price,"seat_limit":seats,
                "project_limit":projects,"api_request_limit":api,"entitlements":entitlements})
        self.stdout.write(self.style.SUCCESS("FlowSuite plans seeded."))
