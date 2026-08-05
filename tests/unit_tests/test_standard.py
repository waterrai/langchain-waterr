"""LangChain standard unit tests (langchain-tests) for each tool."""

from langchain_tests.unit_tests import ToolsUnitTests

from langchain_waterr import (
    WaterrCreateMeetingTool,
    WaterrCreatePersonaTool,
    WaterrCreateScenarioTool,
    WaterrGetMeetingResultsTool,
    WaterrListScenariosTool,
)

PARAMS = {"api_key": "wai_test_key"}


class TestWaterrListScenariosUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[WaterrListScenariosTool]:
        return WaterrListScenariosTool

    @property
    def tool_constructor_params(self) -> dict:
        return PARAMS

    @property
    def tool_invoke_params_example(self) -> dict:
        return {}


class TestWaterrCreatePersonaUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[WaterrCreatePersonaTool]:
        return WaterrCreatePersonaTool

    @property
    def tool_constructor_params(self) -> dict:
        return PARAMS

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"name": "Maya Chen", "job_title": "Senior Technical Recruiter"}


class TestWaterrCreateScenarioUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[WaterrCreateScenarioTool]:
        return WaterrCreateScenarioTool

    @property
    def tool_constructor_params(self) -> dict:
        return PARAMS

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"name": "Backend screen", "type": "interview", "persona_id": "p1"}


class TestWaterrCreateMeetingUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[WaterrCreateMeetingTool]:
        return WaterrCreateMeetingTool

    @property
    def tool_constructor_params(self) -> dict:
        return PARAMS

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"person_name": "Ada Lovelace", "scenario_id": "s1"}


class TestWaterrGetMeetingResultsUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[WaterrGetMeetingResultsTool]:
        return WaterrGetMeetingResultsTool

    @property
    def tool_constructor_params(self) -> dict:
        return PARAMS

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"meeting_id": "m1"}
