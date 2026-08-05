"""Live integration tests — run only when WATERR_API_KEY is set.

These hit the production API read-only (list scenarios) plus a full
create-meeting round trip that is cleaned up afterwards.
"""

import json
import os

import pytest

from langchain_waterr import WaterrClient, WaterrCreateMeetingTool, WaterrListScenariosTool

pytestmark = pytest.mark.skipif(
    not os.environ.get("WATERR_API_KEY"), reason="WATERR_API_KEY not set"
)


def test_list_scenarios_live():
    out = json.loads(WaterrListScenariosTool().invoke({}))
    assert isinstance(out, list)


def test_create_and_delete_meeting_live():
    scenarios = json.loads(WaterrListScenariosTool().invoke({}))
    if not scenarios:
        pytest.skip("no scenarios on this account")
    meeting = json.loads(
        WaterrCreateMeetingTool().invoke(
            {"person_name": "Integration Test", "scenario_id": scenarios[0]["id"]}
        )
    )
    assert meeting.get("id")
    WaterrClient().request("DELETE", f"/meetings/{meeting['id']}")
