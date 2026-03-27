# NEXUS — AI Enterprise Decision & Automation Platform

Multi-agent orchestration platform powered by Claude AI, built with React, Node.js, and PostgreSQL.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   React Frontend                        │
│  Dashboard │ Agents │ Workflows │ Decisions │ Analytics │
└────────────────────┬────────────────────────────────────┘
                     │ REST + SSE
┌────────────────────▼────────────────────────────────────┐
│                Node.js API Server                        │
│  WorkflowEngine │ DecisionEngine │ TaskQueue │ AgentExec │
└────────────────────┬────────────────────────────────────┘
          ┌──────────┼────────────┐
          │          │            │
    ┌─────▼──┐ ┌─────▼───┐ ┌────▼──────┐
    │  PG DB │ │Anthropic│ │ SSE Bus   │
    └────────┘ │  Claude │ │(real-time)│
               └─────────┘ └───────────┘
```

## AI Agents

| Agent | Role | Model |
|-------|------|-------|
| DataSentinel | Data Analysis & Anomaly Detection | claude-opus-4-6 |
| DocuMind | Document Intelligence & Extraction | claude-sonnet-4-6 |
| StrategyCore | Strategic Decision Engine | claude-opus-4-6 |
| ComplianceWatch | Risk & Regulatory Compliance | claude-haiku-4-5 |
| MarketRadar | Market Intelligence | claude-sonnet-4-6 |
| OpsOrchestrator | Workflow Automation & Routing | claude-sonnet-4-6 |

---

## Quick Start

### Prerequisites
- Node.js 18+
- PostgreSQL 15+
- Anthropic API key

### 1. Clone & Install

```bash
git clone https://github.com/your-org/nexus
cd nexus

# Backend
cd backend && npm install

# Frontend
cd ../frontend && npm install
```

### 2. Environment Variables

```bash
# backend/.env
DATABASE_URL=postgresql://user:password@localhost:5432/nexus
ANTHROPIC_API_KEY=sk-ant-...
PORT=4000
NODE_ENV=development
```

### 3. Run with Docker Compose

```bash
docker-compose up -d
```

### 4. Run locally

```bash
# Terminal 1 - API
cd backend && npm run dev

# Terminal 2 - Frontend
cd frontend && npm run dev
```

---

## API Reference

### Agents

```http
GET  /api/agents                      # List all agents
POST /api/agents/:id/chat             # Chat with an agent
POST /api/agents/:id/run              # Run a task on an agent
```

### Workflows

```http
POST /api/workflows/execute           # Execute multi-agent workflow
GET  /api/workflows/:id               # Get workflow status
```

**Example workflow payload:**
```json
{
  "name": "Quarterly Report Analysis",
  "synthesize": true,
  "stages": [
    {
      "parallel": true,
      "agents": [
        { "agent": "data-sentinel", "input": "Analyze Q3 financial data for anomalies" },
        { "agent": "docu-mind",     "input": "Extract key figures from the Q3 report PDF" }
      ]
    },
    {
      "parallel": false,
      "agents": [
        { "agent": "strategy-core", "input": "Recommend strategic actions based on Q3 results", "dependsOn": "data-sentinel" }
      ]
    }
  ]
}
```

### Decisions

```http
POST /api/decisions/evaluate          # Submit for AI evaluation
GET  /api/decisions/pending           # Get human review queue
POST /api/decisions/:id/resolve       # Human approve/reject
```

**Example decision payload:**
```json
{
  "type": "contract_review",
  "requiredConfidence": 90,
  "payload": {
    "document": "...",
    "context": "NDA with TechCorp Inc for SaaS services"
  }
}
```

### Real-time Events (SSE)

```http
GET /api/events
```

Events: `task_queued`, `task_completed`, `task_failed`, `decision_made`, `workflow_completed`

---

## Docker Compose

```yaml
version: '3.9'
services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: nexus
      POSTGRES_USER: nexus
      POSTGRES_PASSWORD: nexus_secret
    ports: ["5432:5432"]
    volumes: [pgdata:/var/lib/postgresql/data]

  api:
    build: ./backend
    ports: ["4000:4000"]
    environment:
      DATABASE_URL: postgresql://nexus:nexus_secret@db:5432/nexus
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    depends_on: [db]

  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:4000
    depends_on: [api]

volumes:
  pgdata:
```

---

## Project Structure

```
nexus/
├── frontend/                  # Next.js React app
│   ├── app/
│   │   ├── page.tsx           # Dashboard
│   │   ├── agents/            # Agent fleet
│   │   ├── workflows/         # Workflow studio
│   │   └── decisions/         # Decision queue
│   ├── components/
│   │   ├── AgentCard.tsx
│   │   ├── WorkflowBuilder.tsx
│   │   ├── DecisionPanel.tsx
│   │   └── LiveFeed.tsx
│   └── lib/
│       ├── api.ts             # API client
│       └── sse.ts             # SSE client
│
├── backend/                   # Node.js API
│   ├── server.js              # Main entry (this file)
│   ├── agents/                # Agent configs & prompts
│   ├── workflows/             # Workflow templates
│   ├── db/                    # Migrations & queries
│   └── utils/
│       ├── queue.js           # Task queue
│       └── events.js          # Event bus
│
└── docker-compose.yml
```

---

## Extending the Platform

### Add a New Agent

```js
// In AGENT_REGISTRY in server.js
"my-new-agent": {
  name: "MyAgent",
  role: "Custom Role",
  model: "claude-sonnet-4-6",
  systemPrompt: "You are MyAgent. Your job is...",
  capabilities: ["capability1", "capability2"],
}
```

### Create a Workflow Template

```json
{
  "name": "Vendor Onboarding",
  "synthesize": true,
  "stages": [
    {
      "parallel": true,
      "agents": [
        { "agent": "compliance-watch", "input": "Review vendor compliance documents" },
        { "agent": "docu-mind",        "input": "Extract vendor contract terms" }
      ]
    },
    {
      "parallel": false,
      "agents": [
        { "agent": "strategy-core", "input": "Recommend vendor tier and engagement level" }
      ]
    }
  ]
}
```

---

## License
MIT
