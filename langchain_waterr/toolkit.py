"""WaterrToolkit — all Waterr tools bundled for agent use."""

from __future__ import annotations

from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import Field

from langchain_waterr._client import DEFAULT_BASE_URL
from langchain_waterr.tools import (
    WaterrCreateMeetingTool,
    WaterrCreatePersonaTool,
    WaterrCreateScenarioTool,
    WaterrGetMeetingResultsTool,
    WaterrListScenariosTool,
)


class WaterrToolkit(BaseToolkit):
    """Toolkit exposing the WaterrAI meetings API to LangChain agents.

    Setup:
        .. code-block:: bash

            pip install langchain-waterr
            export WATERR_API_KEY="wai_..."

    Usage:
        .. code-block:: python

            from langchain_waterr import WaterrToolkit

            toolkit = WaterrToolkit()
            tools = toolkit.get_tools()
    """

    api_key: str | None = Field(
        default=None,
        description="WaterrAI API key (wai_...). Falls back to WATERR_API_KEY env var.",
    )
    base_url: str = Field(default=DEFAULT_BASE_URL)

    def get_tools(self) -> list[BaseTool]:
        kwargs = {"api_key": self.api_key, "base_url": self.base_url}
        return [
            WaterrListScenariosTool(**kwargs),
            WaterrCreatePersonaTool(**kwargs),
            WaterrCreateScenarioTool(**kwargs),
            WaterrCreateMeetingTool(**kwargs),
            WaterrGetMeetingResultsTool(**kwargs),
        ]
