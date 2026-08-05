"""LangChain tools for the WaterrAI meetings API."""

from __future__ import annotations

import json
from typing import Any, Literal

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from langchain_waterr._client import DEFAULT_BASE_URL, WaterrAPIError, WaterrClient


class _WaterrBaseTool(BaseTool):
    """Shared config for all Waterr tools."""

    api_key: str | None = Field(
        default=None,
        description="WaterrAI API key (wai_...). Falls back to WATERR_API_KEY env var.",
    )
    base_url: str = Field(default=DEFAULT_BASE_URL)

    @property
    def _client(self) -> WaterrClient:
        return WaterrClient(api_key=self.api_key, base_url=self.base_url)

    @staticmethod
    def _dump(data: Any) -> str:
        return json.dumps(data, indent=2, default=str)


class _NoInput(BaseModel):
    pass


class WaterrListScenariosTool(_WaterrBaseTool):
    """List the meeting scenarios available on the account."""

    name: str = "waterr_list_scenarios"
    description: str = (
        "List all WaterrAI meeting scenarios on the account. Returns id, name, "
        "description, type (interview | roleplay | upskill | brainstorm) and "
        "persona_id for each. Use this to find a scenario_id before creating a meeting."
    )
    args_schema: type[BaseModel] = _NoInput

    def _run(self, **_: Any) -> str:
        return self._dump(self._client.request("GET", "/scenarios"))

    async def _arun(self, **_: Any) -> str:
        return self._dump(await self._client.arequest("GET", "/scenarios"))


class CreatePersonaInput(BaseModel):
    name: str = Field(description="Name of the AI persona, e.g. 'Maya Chen'. Max 100 chars.")
    job_title: str = Field(description="Persona's job title, e.g. 'Senior Technical Recruiter'.")
    demeanor: (
        Literal[
            "friendly",
            "analytical",
            "empathetic",
            "curious",
            "enthusiastic",
            "critical",
            "casual",
            "blunt",
            "assertive",
            "neutral",
        ]
        | None
    ) = Field(default=None, description="Personality style of the persona.")
    background: str | None = Field(
        default=None, description="Detailed background information about the persona."
    )
    gender: str | None = Field(
        default=None, description="Persona gender, used for voice/avatar defaults."
    )


class WaterrCreatePersonaTool(_WaterrBaseTool):
    """Create an AI persona that runs meetings."""

    name: str = "waterr_create_persona"
    description: str = (
        "Create a WaterrAI persona — the AI character that joins the video call, "
        "with a name, job title, demeanor and background. Returns the persona id "
        "needed to create a scenario."
    )
    args_schema: type[BaseModel] = CreatePersonaInput

    def _run(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(self._client.request("POST", "/personas", json=body))

    async def _arun(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(await self._client.arequest("POST", "/personas", json=body))


class CreateScenarioInput(BaseModel):
    name: str = Field(description="Name of the scenario. Max 100 chars.")
    type: Literal["interview", "roleplay", "upskill", "brainstorm"] = Field(
        description="Kind of meeting this scenario runs."
    )
    persona_id: str = Field(description="ID of the persona that runs the meeting.")
    prompt: str | None = Field(
        default=None,
        description="Meeting script controlling persona behavior during the call.",
    )
    description: str | None = Field(default=None, description="Scenario description.")
    welcome_message: str | None = Field(
        default=None, description="First message shown when a participant enters."
    )
    goals: list[str] | None = Field(
        default=None, description="Goal IDs to attach; the analysis scores against these."
    )


class WaterrCreateScenarioTool(_WaterrBaseTool):
    """Create a meeting scenario (script + persona + goals)."""

    name: str = "waterr_create_scenario"
    description: str = (
        "Create a WaterrAI meeting scenario: the reusable definition of a meeting — "
        "its script (prompt), the persona that runs it, and optional goals to score "
        "against. Returns the scenario id needed to create meetings."
    )
    args_schema: type[BaseModel] = CreateScenarioInput

    def _run(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(self._client.request("POST", "/scenarios", json=body))

    async def _arun(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(await self._client.arequest("POST", "/scenarios", json=body))


class CreateMeetingInput(BaseModel):
    person_name: str = Field(description="Name of the human participant joining the session.")
    scenario_id: str = Field(description="UUID of the scenario to run. Must exist.")
    note_context: str | None = Field(
        default=None,
        description=(
            "Session-specific context injected into the AI prompt for this meeting "
            "only, without modifying the scenario (e.g. the candidate's resume or "
            "the account's CRM notes)."
        ),
    )
    meeting_type: Literal["regular", "instant"] = Field(
        default="regular", description="Meeting type. Defaults to 'regular'."
    )


class WaterrCreateMeetingTool(_WaterrBaseTool):
    """Dispatch an AI-run video meeting and get the join URL."""

    name: str = "waterr_create_meeting"
    description: str = (
        "Create (dispatch) a WaterrAI meeting: a real-time video call run by an AI "
        "persona. Returns the meeting id and a meeting_url join link to hand to the "
        "human participant. Use note_context to give the persona session-specific "
        "context. After the call ends, fetch results with waterr_get_meeting_results."
    )
    args_schema: type[BaseModel] = CreateMeetingInput

    def _run(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(self._client.request("POST", "/meetings", json=body))

    async def _arun(self, **kwargs: Any) -> str:
        body = {k: v for k, v in kwargs.items() if v is not None}
        return self._dump(await self._client.arequest("POST", "/meetings", json=body))


class GetMeetingResultsInput(BaseModel):
    meeting_id: str = Field(description="ID of the meeting to fetch results for.")
    include_transcript: bool = Field(
        default=False, description="Also fetch the full transcript (can be long)."
    )


class WaterrGetMeetingResultsTool(_WaterrBaseTool):
    """Fetch meeting status plus the post-meeting analysis."""

    name: str = "waterr_get_meeting_results"
    description: str = (
        "Get the status and results of a WaterrAI meeting: meeting details plus the "
        "post-meeting analysis (summary, goal scores with feedback, strengths, "
        "growth areas). The analysis exists only after the meeting has ended and "
        "been analyzed; until then the 'analysis' field is null. Set "
        "include_transcript=true to also return the full transcript."
    )
    args_schema: type[BaseModel] = GetMeetingResultsInput

    def _collect(self, meeting_id: str, include_transcript: bool) -> dict:
        client = self._client
        result: dict = {"meeting": client.request("GET", f"/meetings/{meeting_id}")}
        try:
            result["analysis"] = client.request("GET", f"/analyses/meeting/{meeting_id}")
        except WaterrAPIError as e:
            if e.status_code != 404:
                raise
            result["analysis"] = None
        if include_transcript:
            try:
                result["transcript"] = client.request("GET", f"/transcripts/meeting/{meeting_id}")
            except WaterrAPIError as e:
                if e.status_code != 404:
                    raise
                result["transcript"] = None
        return result

    async def _acollect(self, meeting_id: str, include_transcript: bool) -> dict:
        client = self._client
        result: dict = {"meeting": await client.arequest("GET", f"/meetings/{meeting_id}")}
        try:
            result["analysis"] = await client.arequest("GET", f"/analyses/meeting/{meeting_id}")
        except WaterrAPIError as e:
            if e.status_code != 404:
                raise
            result["analysis"] = None
        if include_transcript:
            try:
                result["transcript"] = await client.arequest(
                    "GET", f"/transcripts/meeting/{meeting_id}"
                )
            except WaterrAPIError as e:
                if e.status_code != 404:
                    raise
                result["transcript"] = None
        return result

    def _run(self, meeting_id: str, include_transcript: bool = False, **_: Any) -> str:
        return self._dump(self._collect(meeting_id, include_transcript))

    async def _arun(self, meeting_id: str, include_transcript: bool = False, **_: Any) -> str:
        return self._dump(await self._acollect(meeting_id, include_transcript))
