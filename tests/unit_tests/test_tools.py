"""Behavior tests for Waterr tools with a mocked HTTP layer."""

import json

import pytest

from langchain_waterr import (
    WaterrClient,
    WaterrCreateMeetingTool,
    WaterrGetMeetingResultsTool,
    WaterrListScenariosTool,
    WaterrToolkit,
)
from langchain_waterr._client import WaterrAPIError

API_KEY = "wai_test_key"


def test_client_requires_api_key(monkeypatch):
    monkeypatch.delenv("WATERR_API_KEY", raising=False)
    with pytest.raises(ValueError, match="WATERR_API_KEY"):
        WaterrClient()


def test_client_reads_env_key(monkeypatch):
    monkeypatch.setenv("WATERR_API_KEY", API_KEY)
    assert WaterrClient().api_key == API_KEY


def test_toolkit_returns_five_tools():
    tools = WaterrToolkit(api_key=API_KEY).get_tools()
    assert [t.name for t in tools] == [
        "waterr_list_scenarios",
        "waterr_create_persona",
        "waterr_create_scenario",
        "waterr_create_meeting",
        "waterr_get_meeting_results",
    ]


def test_create_meeting_drops_none_fields(monkeypatch):
    captured = {}

    def fake_request(self, method, path, json=None):
        captured.update({"method": method, "path": path, "body": json})
        return {"id": "m1", "meeting_url": "https://waterr.ai/join/m1", "status": "created"}

    monkeypatch.setattr(WaterrClient, "request", fake_request)
    tool = WaterrCreateMeetingTool(api_key=API_KEY)
    out = tool.invoke({"person_name": "Ada", "scenario_id": "s1"})

    assert captured["method"] == "POST"
    assert captured["path"] == "/meetings"
    assert captured["body"] == {
        "person_name": "Ada",
        "scenario_id": "s1",
        "meeting_type": "regular",
    }
    assert json.loads(out)["meeting_url"] == "https://waterr.ai/join/m1"


def test_list_scenarios(monkeypatch):
    monkeypatch.setattr(
        WaterrClient,
        "request",
        lambda self, method, path, json=None: [{"id": "s1", "name": "Screen", "type": "interview"}],
    )
    out = WaterrListScenariosTool(api_key=API_KEY).invoke({})
    assert json.loads(out)[0]["id"] == "s1"


def test_get_meeting_results_tolerates_missing_analysis(monkeypatch):
    def fake_request(self, method, path, json=None):
        if path == "/meetings/m1":
            return {"id": "m1", "status": "ended"}
        if path == "/analyses/meeting/m1":
            raise WaterrAPIError(404, "Analysis not found for this meeting")
        raise AssertionError(f"unexpected path {path}")

    monkeypatch.setattr(WaterrClient, "request", fake_request)
    out = json.loads(WaterrGetMeetingResultsTool(api_key=API_KEY).invoke({"meeting_id": "m1"}))
    assert out["meeting"]["status"] == "ended"
    assert out["analysis"] is None
    assert "transcript" not in out


def test_get_meeting_results_with_analysis_and_transcript(monkeypatch):
    def fake_request(self, method, path, json=None):
        return {
            "/meetings/m1": {"id": "m1", "status": "ended"},
            "/analyses/meeting/m1": {"summary": "Strong candidate", "average_score": 8},
            "/transcripts/meeting/m1": {"turns": ["hello"]},
        }[path]

    monkeypatch.setattr(WaterrClient, "request", fake_request)
    out = json.loads(
        WaterrGetMeetingResultsTool(api_key=API_KEY).invoke(
            {"meeting_id": "m1", "include_transcript": True}
        )
    )
    assert out["analysis"]["average_score"] == 8
    assert out["transcript"]["turns"] == ["hello"]


def test_non_404_errors_propagate(monkeypatch):
    def fake_request(self, method, path, json=None):
        if path == "/meetings/m1":
            return {"id": "m1"}
        raise WaterrAPIError(500, "boom")

    monkeypatch.setattr(WaterrClient, "request", fake_request)
    with pytest.raises(WaterrAPIError, match="500"):
        WaterrGetMeetingResultsTool(api_key=API_KEY).invoke({"meeting_id": "m1"})


async def test_create_meeting_async(monkeypatch):
    async def fake_arequest(self, method, path, json=None):
        return {"id": "m2", "meeting_url": "https://waterr.ai/join/m2"}

    monkeypatch.setattr(WaterrClient, "arequest", fake_arequest)
    out = await WaterrCreateMeetingTool(api_key=API_KEY).ainvoke(
        {"person_name": "Ada", "scenario_id": "s1"}
    )
    assert json.loads(out)["id"] == "m2"
