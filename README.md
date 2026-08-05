# 🦜️🔗 langchain-waterr

LangChain integration for [WaterrAI](https://waterr.ai) — give your agents the ability to run **real-time AI video meetings** and act on what happened in them.

A LangChain/LangGraph agent can already think, search, and call tools. With `langchain-waterr` it can also **take a meeting**: dispatch an AI persona into a live video call (it sees, hears, and speaks), hand the join link to a human, and read back a transcript plus a goal-scored analysis when the call ends.

Built for interviews, sales roleplay, discovery calls, testimonials, onboarding — any flow where your agent needs a real conversation with a human.

## Installation

```bash
pip install langchain-waterr
```

Get an API key at [waterr.ai/settings?tab=api-keys](https://waterr.ai/settings?tab=api-keys) and set it:

```bash
export WATERR_API_KEY="wai_..."
```

## Tools

| Tool | What it does |
|---|---|
| `WaterrListScenariosTool` | List meeting scenarios on the account |
| `WaterrCreatePersonaTool` | Create the AI character (name, job title, demeanor, background) |
| `WaterrCreateScenarioTool` | Define a reusable meeting: script, persona, goals |
| `WaterrCreateMeetingTool` | Dispatch a meeting, get the join URL for the human |
| `WaterrGetMeetingResultsTool` | Fetch status + post-meeting analysis (summary, goal scores, strengths, growth areas, optional transcript) |

All five come bundled in `WaterrToolkit`.

## Quickstart

```python
from langchain_waterr import WaterrToolkit

toolkit = WaterrToolkit()  # reads WATERR_API_KEY from the environment
tools = toolkit.get_tools()
```

Use with any tool-calling model:

```python
from langchain.chat_models import init_chat_model

llm = init_chat_model("claude-sonnet-5", model_provider="anthropic")
llm_with_tools = llm.bind_tools(tools)

llm_with_tools.invoke(
    "Set up a screening interview for Ada Lovelace using our backend-engineer "
    "scenario and give me the link to send her."
)
```

Or in a LangGraph agent:

```python
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(llm, tools)
agent.invoke({
    "messages": [(
        "user",
        "Ada finished her interview (meeting m_123). Summarize how she did "
        "against the goals and flag any growth areas.",
    )]
})
```

### Direct tool use

```python
from langchain_waterr import WaterrCreateMeetingTool, WaterrGetMeetingResultsTool

meeting = WaterrCreateMeetingTool().invoke({
    "person_name": "Ada Lovelace",
    "scenario_id": "<scenario-uuid>",
    "note_context": "Ada is applying for the backend role; focus on distributed systems.",
})
# → returns meeting id + meeting_url join link

results = WaterrGetMeetingResultsTool().invoke({
    "meeting_id": "<meeting-id>",
    "include_transcript": True,
})
# → meeting status, analysis (summary, goal scores, strengths, growth areas), transcript
```

## Docs

- WaterrAI API reference: [docs.waterr.ai](https://docs.waterr.ai)
- OpenAPI spec: [docs.waterr.ai/openapi.yaml](https://docs.waterr.ai/openapi.yaml)

## Development

```bash
uv venv && uv pip install -e '.[test]'
pytest tests/unit_tests            # no network needed
WATERR_API_KEY=wai_... pytest tests/integration_tests
```

## License

MIT
