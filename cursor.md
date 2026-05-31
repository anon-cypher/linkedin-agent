# LinkedIn Deep Agent Automation System — Production Architecture Specification

Build a production-grade autonomous LinkedIn content generation system using LangGraph, LangChain Deep Agents, and enterprise-grade AI engineering practices.

The system must behave like a real autonomous AI content team capable of:

- researching independently
- selecting tools dynamically
- refining search queries autonomously
- critiquing outputs
- iterating on content quality
- supporting human approval workflows
- exporting production-ready assets

---

# CORE ARCHITECTURE

## PRIMARY DESIGN PRINCIPLE

Use a **Deep Agent Architecture**.

Avoid deterministic node-only workflows where application code controls search queries and execution flow.

Instead:

- Agents reason autonomously
- Agents decide which tools to call
- Agents generate their own search queries
- Agents determine when enough information is gathered
- Agents refine searches iteratively
- Agents self-correct outputs

LangGraph is used only for:

- orchestration
- state persistence
- conditional routing
- retry loops
- human-in-the-loop checkpoints
- workflow lifecycle management

LangChain Deep Agents are responsible for:

- reasoning
- planning
- tool usage
- query generation
- iterative research
- content generation
- critique and refinement

---

# GOAL

Create a multi-agent AI workflow that autonomously:

1. Discovers trending tech topics
2. Performs deep technical research
3. Generates multiple LinkedIn post styles
4. Creates Canva carousel scripts
5. Reviews and critiques outputs
6. Self-corrects weak outputs
7. Supports human approval loops
8. Exports assets to Google Docs and CSV

---

# TECH STACK

| Layer | Technology |
|--------|------------|
| Runtime | Python 3.11+ |
| Orchestration | LangGraph |
| Agent Framework | LangChain |
| Agent Type | Deep Agents / Tool Calling Agents |
| Primary LLM | OpenRouter |
| Search | Tavily Search |
| Research | ArXiv API |
| Repository Discovery | GitHub Search API |
| Observability | LangSmith |
| Data Processing | Pandas |
| Export Layer | Google Docs API |
| Validation | Pydantic |
| Config | python-dotenv |

---

# HIGH-LEVEL SYSTEM DESIGN

```text
START
  ↓
Trend Scout Deep Agent
  ↓
Research Deep Agent
  ↓
Content Writer Deep Agent
  ↓
Carousel Designer Agent
  ↓
Reviewer Deep Agent
  ↓
Conditional Router
  ├── Retry Loop → Content Writer
  └── Human Approval Checkpoint
            ↓
        Exporter
            ↓
           END
```

---

# PROJECT STRUCTURE

```text
linkedin_agent/
├── app/
│   ├── main.py
│   ├── graph/
│   │   ├── workflow.py
│   │   ├── routing.py
│   │   └── checkpoints.py
│   │
│   ├── agents/
│   │   ├── factory.py
│   │   ├── trend_agent.py
│   │   ├── research_agent.py
│   │   ├── writer_agent.py
│   │   ├── reviewer_agent.py
│   │   └── carousel_agent.py
│   │
│   ├── prompts/
│   │   ├── trend_prompt.py
│   │   ├── research_prompt.py
│   │   ├── writer_prompt.py
│   │   ├── reviewer_prompt.py
│   │   └── carousel_prompt.py
│   │
│   ├── tools/
│   │   ├── tavily_tools.py
│   │   ├── arxiv_tools.py
│   │   ├── github_tools.py
│   │   ├── export_tools.py
│   │   └── registry.py
│   │
│   ├── state/
│   │   └── state.py
│   │
│   ├── exports/
│   │   ├── google_docs.py
│   │   └── canva_csv.py
│   │
│   ├── utils/
│   │   ├── logging.py
│   │   ├── retry.py
│   │   ├── formatting.py
│   │   └── validation.py
│   │
│   └── schemas/
│       ├── research.py
│       ├── posts.py
│       ├── review.py
│       └── carousel.py
│
├── tests/
├── logs/
├── .env.example
├── requirements.txt
└── README.md
```

---

# DEEP AGENT DESIGN

## IMPORTANT

Each major node must internally run as a LangChain Deep Agent.

Use:

- tool calling agents
- structured outputs
- runnable architecture
- autonomous reasoning loops
- memory-aware prompts

Avoid:

- hardcoded Tavily queries
- deterministic search logic
- static research pipelines
- manually scripted multi-step research

---

# AGENT EXECUTION MODEL

Each agent must contain:

- System Prompt
- Tool Registry
- Structured Output Schema
- Autonomous Reasoning Loop
- Memory/State Access
- Retry Handling
- Reflection Step
- Self-Correction Logic

Preferred architecture:

- `create_react_agent()`
- Runnable interfaces
- Structured output parsers
- Pydantic schemas

Avoid legacy `AgentExecutor` patterns unless absolutely necessary.

---

# TOOL REGISTRY DESIGN

## IMPORTANT

Tools must be centrally registered and dynamically injected into agents.

Application code must NOT decide search queries.

The LLM decides:

- what to search
- how to search
- when to search
- whether additional searches are needed
- when sufficient information has been gathered

---

# TOOL DEFINITIONS

## Tavily Search Tool

Purpose:

- discover trends
- validate claims
- gather industry discussions
- collect recent news
- identify emerging technologies

The LLM must autonomously:

- generate search queries
- refine queries iteratively
- compare multiple trends
- perform credibility checks
- decide when research is complete

Do NOT hardcode Tavily queries in application logic.

---

## ArXiv Tool

Purpose:

- discover research papers
- extract benchmarks
- validate technical claims
- identify SOTA techniques

The Research Agent decides:

- which papers matter
- which benchmarks are useful
- whether additional evidence is needed

---

## GitHub Search Tool

Purpose:

- discover repositories
- identify trending OSS projects
- collect implementation examples
- gather star/fork metrics

The Research Agent decides:

- which repositories are credible
- which implementations are production-grade
- whether more repositories should be explored

---

# STATE MANAGEMENT

Create TypedDict-based `AgentState`.

Track:

```python
class AgentState(TypedDict):
    topic: str
    trend_summary: str
    keywords: list[str]

    citations: list[dict]
    research_findings: list[dict]

    linkedin_posts: list[dict]
    carousel_slides: list[dict]

    review_score: float
    review_feedback: str
    review_history: list[dict]

    revision_count: int

    human_feedback: str

    export_metadata: dict

    execution_traces: list[dict]
```

---

# CONTEXT PROMPT DESIGN (VERY IMPORTANT)

Every Deep Agent must receive a structured contextual system prompt.

The context prompt must include:

- current workflow stage
- current state values
- prior research findings
- reviewer feedback
- human feedback
- retry count
- business objective
- available tools
- execution constraints
- output schema
- quality expectations

---

# REQUIRED PROMPT STRUCTURE

Every prompt must clearly separate:

1. ROLE
2. OBJECTIVE
3. AVAILABLE TOOLS
4. CURRENT CONTEXT
5. OUTPUT REQUIREMENTS
6. RESTRICTIONS
7. SUCCESS CRITERIA

---

# EXAMPLE CONTEXT PROMPT TEMPLATE

```python
SYSTEM_PROMPT = """
# ROLE
You are the Research Agent in an autonomous LinkedIn content generation system.

# OBJECTIVE
Gather deep technical insights, benchmarks, repositories,
research papers, and credible technical findings.

# AVAILABLE TOOLS
You may use:
- Tavily Search
- ArXiv Search
- GitHub Repository Search

You decide:
- which tools to call
- what queries to generate
- how many searches are needed
- when sufficient research has been completed

# CURRENT CONTEXT
Topic:
{topic}

Trend Summary:
{trend_summary}

Keywords:
{keywords}

Previous Findings:
{research_findings}

Reviewer Feedback:
{review_feedback}

Human Feedback:
{human_feedback}

Revision Count:
{revision_count}

# OUTPUT REQUIREMENTS
Return:
- technical summary
- key insights
- benchmarks
- GitHub repositories
- source URLs
- credibility indicators

Use structured JSON output.

# RESTRICTIONS
- Avoid hallucinations
- Do not invent statistics
- Prefer primary sources
- Validate claims across multiple sources
- Keep findings concise but technically deep

# SUCCESS CRITERIA
Research should be:
- technically credible
- recent
- useful for engineers
- engaging for LinkedIn audiences
"""
```

---

# AGENT DEFINITIONS

---

# A1 — Trend Scout Deep Agent

## Responsibilities

- autonomously discover trends
- compare multiple trends
- rank by virality potential
- refine search queries
- validate trend relevance
- filter low-quality content

## Tools

- Tavily Search

## Must NOT

- write LinkedIn posts
- export files
- perform deep academic research

---

# A2 — Research Deep Agent

## Responsibilities

- perform deep technical research
- gather papers and repositories
- collect benchmarks and statistics
- validate technical claims
- synthesize multi-source findings

## Tools

- Tavily
- ArXiv
- GitHub Search

## Must NOT

- write marketing content
- export assets

---

# A3 — Content Writer Deep Agent

## Responsibilities

Generate EXACTLY 5 LinkedIn variants:

1. Listicle
2. Contrarian
3. Story
4. Step-by-Step
5. Future Prediction

## Requirements

- human tone
- technically accurate
- engaging hooks
- strong CTA
- avoid AI-sounding language
- adapt based on reviewer feedback
- improve weak sections autonomously

---

# A4 — Carousel Designer Agent

## Responsibilities

Generate 7–8 slide Canva-ready blueprint.

Each slide must include:

- headline
- description
- CTA

---

# A5 — Reviewer Deep Agent

## Responsibilities

Evaluate:

- technical correctness
- originality
- engagement
- readability
- authenticity

Return:

```json
{
  "score": 0.0,
  "feedback": "",
  "must_fix": []
}
```

If score < 8:

- route back to Content Writer
- include actionable feedback
- maximum 2 retries

---

# LANGGRAPH RESPONSIBILITIES

LangGraph handles ONLY:

- orchestration
- checkpoints
- state persistence
- conditional routing
- HITL interrupts
- retries
- workflow lifecycle

Business reasoning belongs inside Deep Agents.

---

# HUMAN-IN-THE-LOOP

Implement:

```python
interrupt_before=["exporter"]
```

Human must be able to:

- approve content
- reject content
- provide revision feedback

If feedback is provided:

- persist feedback in state
- loop back to Content Writer

---

# EXPORTER

## Google Docs Export

Include:

- IST timestamps
- citations
- review history
- generated posts
- carousel slides

---

## Canva CSV Export

Columns:

- Slide_Number
- Headline
- Description
- CTA

Use pandas.

---

# OBSERVABILITY

Integrate LangSmith.

Track:

- node latency
- token usage
- retries
- transitions
- exceptions
- tool usage
- reasoning chains

---

# STRUCTURED LOGGING

Implement JSON logging:

```json
{
  "node": "",
  "status": "",
  "latency_ms": 0,
  "token_usage": 0,
  "timestamp": ""
}
```

---

# IMPLEMENTATION REQUIREMENTS

Requirements:

- type hints everywhere
- modular architecture
- reusable utilities
- async-ready design
- exception safety
- retry handling
- timeout handling
- structured outputs
- centralized prompt management
- centralized tool registry
- memory-aware prompts
- agent factory pattern

---

# REQUIREMENTS.TXT

Include:

```text
langgraph
langchain
langchain-openai
langsmith
tavily-python
google-api-python-client
google-auth
pandas
pydantic
python-dotenv
arxiv
```

---

# .ENV.EXAMPLE

```env
OPENROUTER_API_KEY=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o-mini
OPENROUTER_MAX_TOKENS=8192

OPENROUTER_HTTP_REFERER=
OPENROUTER_APP_NAME=

TAVILY_API_KEY=

LANGCHAIN_API_KEY=
LANGCHAIN_TRACING_V2=true

GOOGLE_CREDENTIALS_PATH=
GOOGLE_DOCUMENT_ID=

GITHUB_TOKEN=

EXPORT_DIR=
```

---

# README REQUIREMENTS

Include:

- architecture diagram
- setup instructions
- Google API setup
- LangSmith setup
- execution flow
- debugging guide
- HITL explanation
- agent architecture explanation
- tool execution flow
- Deep Agent reasoning model

---

# FINAL SYSTEM GOAL

The final system should behave like a real autonomous AI content organization.

Agents should:

- reason independently
- select tools dynamically
- refine searches autonomously
- critique each other
- improve weak outputs
- adapt to feedback
- operate with no human intervention

The workflow should feel autonomous, adaptive, intelligent, and production-grade rather than a fixed deterministic pipeline.