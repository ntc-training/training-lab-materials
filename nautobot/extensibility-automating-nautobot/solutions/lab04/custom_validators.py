from nautobot.data_validation.custom_validators import (
    DataComplianceRule,
)

class DeviceHasPlatform(DataComplianceRule):
    model = "dcim.device"
    enforce = False

    def audit(self):
        if self.context["obj"].platform is None:
            self.compliance_error(
                {"platform": "No platform."}
            )
