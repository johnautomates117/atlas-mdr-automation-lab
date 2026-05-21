from __future__ import annotations

from services.privacy.policies import PrivacyPolicy
from services.privacy.router import PrivacyRouter


def test_cloud_preview_is_redacted_and_not_allowed_to_send() -> None:
    output = PrivacyRouter(PrivacyPolicy(cloud_enabled=False)).cloud_preview(
        {"hostname": "WIN-LAPTOP-22", "username": "alice"}
    )

    assert output["privacy_route"] == "CLOUD_PREVIEW"
    assert output["allowed_to_send"] is False
    assert output["redacted_payload"]["hostname"] == "[HOSTNAME_1]"


def test_cloud_confirm_requires_enabled_policy_and_confirmation() -> None:
    router = PrivacyRouter(PrivacyPolicy(cloud_enabled=True))
    output = router.cloud_confirm({"username": "alice"}, confirmed=True)

    assert output["privacy_route"] == "CLOUD_CONFIRMED"
    assert output["allowed_to_send"] is True
    assert output["redacted_payload"]["username"] == "[USER_1]"

