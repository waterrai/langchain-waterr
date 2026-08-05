"""LangChain integration for WaterrAI — AI-run video meetings for agents.

Docs: https://docs.waterr.ai
"""

from langchain_waterr._client import WaterrAPIError, WaterrClient
from langchain_waterr.toolkit import WaterrToolkit
from langchain_waterr.tools import (
    WaterrCreateMeetingTool,
    WaterrCreatePersonaTool,
    WaterrCreateScenarioTool,
    WaterrGetMeetingResultsTool,
    WaterrListScenariosTool,
)

__version__ = "0.1.0"

__all__ = [
    "WaterrAPIError",
    "WaterrClient",
    "WaterrToolkit",
    "WaterrCreateMeetingTool",
    "WaterrCreatePersonaTool",
    "WaterrCreateScenarioTool",
    "WaterrGetMeetingResultsTool",
    "WaterrListScenariosTool",
]
