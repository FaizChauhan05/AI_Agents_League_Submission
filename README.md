# Reasoning Agents Starter Kit

This app is a Streamlit demo for the Microsoft Foundry Reasoning Agents challenge.

## What it demonstrates

- A synthetic enterprise learning system
- Multi-agent style orchestration for:
  - Learning Path Curator
  - Study Plan Generator
  - Engagement Agent
  - Assessment Agent
  - Manager Insights Agent
- Optional Foundry narration when an Azure AI Projects endpoint is configured
- Foundry IQ grounding for the learning-path and assessment narration when your agent is attached to a web knowledge base

## Data policy

All learners, documents, schedules, and work signals in this demo are synthetic.
Do not replace them with real customer data, employee data, credentials, or PII.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in your values.
4. Sign in to Azure:

```bash
az login
```

5. Run the app:

```bash
streamlit run app.py
```

## Environment variables

- `AZURE_AI_PROJECT_ENDPOINT`
- `AZURE_AI_AGENT_NAME`

Legacy names are also supported:

- `FOUNDRY_PROJECT_ENDPOINT`
- `FOUNDRY_AGENT_NAME`

## Foundry IQ note

If your Foundry agent is already connected to a web knowledge base, this app can use that agent directly. The important part is that the agent itself is configured to retrieve from Foundry IQ and return grounded answers with citations.
