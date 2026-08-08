# Enterprise AI Collaboration Hub (EACH)
## Documentation Suite

---

## Artifact 1: README.md

```markdown
# Enterprise AI Collaboration Hub (EACH)

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Version](https://img.shields.io/badge/version-1.4.2-green.svg)]()
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()

The **Enterprise AI Collaboration Hub (EACH)** is an enterprise-grade orchestration engine and communication bus designed to enable heterogenous AI agents from different vendors (OpenAI, Anthropic, Google, Cohere, Meta, etc.) to collaborate, negotiate, and execute complex, multi-step business workflows.

By abstracting vendor-specific APIs into a unified, stateful communication protocol, EACH solves the "siloed intelligence" problem, allowing specialized LLMs to work as cohesive virtual departments.

---

## Key Features

*   **Unified Agent Communication Protocol (UACP):** A standardized, JSON-based messaging and negotiation protocol that translates proprietary message, tool-calling, and token structures on the fly.
*   **Semantic Translation Engine:** Dynamically translates system prompts, system contexts, and structural schema between models to maintain behavioral consistency across vendors (e.g., adapting Claude's XML style to GPT's JSON-schema style).
*   **Stateful Agent Session Board (SASB):** A high-performance, Redis-backed state machine tracking conversations, execution DAGs (Directed Acyclic Graphs), state rollbacks, and transaction consensus.
*   **Enterprise-Grade Guardrails:** Real-time PII masking, cost limits, rate-limit smoothing, and cryptographic payload verification between untrusted partner agents.
*   **Vendor Failover & Redundancy:** Automatic routing of tasks to secondary models (e.g., switching from Claude 3.5 Sonnet to GPT-4o) if rate limits or outages occur, without breaking execution state.

---

## System Architecture

```
                  ┌────────────────────────────────────────┐
                  │          EACH Control Plane            │
                  │  ┌──────────────────────────────────┐  │
                  │  │   Semantic Translation Engine    │  │
                  │  └──────────────────┬───────────────┘  │
                  │                     │                  │
                  │  ┌──────────────────▼───────────────┐  │
                  │  │  Stateful Session Board (SASB)   │  │
                  │  └──────────────────┬───────────────┘  │
                  │                     │                  │
                  │  ┌──────────────────▼───────────────┐  │
                  │  │     Consensus & Guardrails       │  │
                  │  └──────────────────┬───────────────┘  │
                  └─────────────────────┼──────────────────┘
                                        │ (UACP Protocol)
         ┌──────────────────────────────┼──────────────────────────────┐
         ▼                              ▼                              ▼
┌──────────────────┐          ┌──────────────────┐           ┌──────────────────┐
│  OpenAI Adapter  │          │Anthropic Adapter │           │  Gemini Adapter  │
│    (GPT-4o)      │          │(Claude 3.5 Opus) │           │(Gemini 1.5 Pro)  │
└──────────────────┘          └──────────────────┘           └──────────────────┘
```

---

## Quick Start (3-Minute Setup)

Get EACH running locally with Docker Compose:

```bash
# Clone the repository
git clone https://github.com/enterprise-ai/each.git
cd each

# Setup your API keys in the environment file
cp .env.example .env
nano .env

# Spin up core engine, database, caching layer, and local dashboard
docker-compose up -d --build

# Verify the orchestration service is healthy
curl http://localhost:8080/health
```

Output:
```json
{
  "status": "healthy",
  "version": "1.4.2",
  "dependencies": {
    "redis": "connected",
    "postgres": "connected",
    "adapters": ["openai", "anthropic", "google"]
  }
}
```

---

## Supported Ecosystems

| Vendor | Native Models Supported | Adapter Implementation | State |
| :--- | :--- | :--- | :--- |
| **OpenAI** | GPT-4o, GPT-4-turbo, GPT-3.5-turbo | SDK v1.x Wrapper | Production |
| **Anthropic** | Claude 3.5 Sonnet, Claude 3 Opus | Messages API v2 | Production |
| **Google** | Gemini 1.5 Pro, Gemini 1.5 Flash | Vertex AI SDK | Production |
| **Meta** | Llama 3 (via Groq/AnyScale/Ollama) | OpenAI-Compatible API | Beta |
| **Cohere** | Command R+, Command R | Native SDK | Beta |

---

## Documentation Index

To explore the full documentation suite, please reference the following guides:

*   [Installation Guide](./INSTALL.md): Step-by-step setup instructions for local development, Docker, and hybrid-cloud deployments.
*   [User & Developer Guide](./USER_GUIDE.md): Concepts, schemas, dashboard walk-throughs, and tutorials for building your first multi-agent workflow.
*   [API Reference](./API_REF.md): Complete specifications for REST APIs, WebSockets, and UACP models.
*   [Production Deployment Guide](./DEPLOYMENT.md): Architecture designs, Helm charts, Kubernetes configurations, and day-2 operations runbooks.
```

---

## Artifact 2: Installation Guide (INSTALL.md)

```markdown
# Installation & Configuration Guide

This document describes how to install, configure, and bootstrap the Enterprise AI Collaboration Hub (EACH) environment. 

---

## System Requirements

### Hardware Requirements
*   **Minimum:** 2 vCPUs, 4 GB RAM, 10 GB SSD.
*   **Recommended (Production):** 4 vCPUs, 16 GB RAM, 50 GB NVMe SSD.

### Software Prerequisites
*   Docker Engine v20.10.0+ and Docker Compose v2.20.0+
*   *Or* Node.js v18.16.0+ (LTS) & Python 3.10+ (if deploying bare-metal)
*   Redis Enterprise or Open Source v7.0+ (with Keyspace Notifications enabled)
*   PostgreSQL v15+

---

## Option A: Quick Docker Deployment (Recommended)

Docker Compose orchestrates the API Gateway, Translation Engine, Orchestrator Core, Redis, and Postgres in seconds.

### Step 1: Clone the Repository
```bash
git clone https://github.com/enterprise-ai/each.git
cd each
```

### Step 2: Configure Environment Variables
Copy the template and populate it with your vendor credentials:
```bash
cp .env.example .env
```

Edit `.env` and fill out the critical tokens:
```env
# EACH General Core Settings
PORT=8080
NODE_ENV=production
JWT_SECRET=super-secret-key-change-in-production-please
ENCRYPTION_KEY=32_byte_hexadecimal_string_for_at_rest_secrets

# Database & Cache Config
DATABASE_URL=postgresql://each_user:each_password@postgres:5432/each_db
REDIS_URL=redis://redis:6379/0

# LLM Vendor API Credentials
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXX
ANTHROPIC_API_KEY=sk-ant-api03-XXXXXXXXXXXXXXXXXXXXXXXX
GOOGLE_APPLICATION_CREDENTIALS=/app/secrets/gcp-service-account.json
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXX
COHERE_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXX

# Guardrails
ENABLE_PII_MASKING=true
MAX_BUDGET_PER_SESSION_USD=5.00
```

### Step 3: Launch Services
```bash
docker-compose up -d
```

### Step 4: Verify the Installation
Validate that all containers are healthy:
```bash
docker-compose ps
```
Run a smoke-test integration script:
```bash
docker-compose exec core npm run test:integration
```

---

## Option B: Local Developer Bare-Metal Setup

Use this method if you need to debug core microservices, build custom translation engines, or run an IDE debugger natively.

### Prerequisites Check
```bash
node -v    # Expected: v18.x or v20.x
python3 -V # Expected: 3.10.x or higher
redis-cli ping # Expected: PONG
pg_isready     # Expected: accepting connections
```

### 1. Database & Cache Initialization
Create the database and enable Redis Keyspace Notifications (crucial for real-time agent execution timeouts):
```bash
# In PostgreSQL terminal
CREATE DATABASE each_db;
CREATE USER each_user WITH ENCRYPTED PASSWORD 'each_password';
GRANT ALL PRIVILEGES ON DATABASE each_db TO each_user;

# In terminal config (Redis)
redis-cli CONFIG SET notify-keyspace-events Ex
```

### 2. Core Service Installation
```bash
# Navigate to core path
cd services/core

# Install dependencies
npm ci

# Run Prisma migrations
npx prisma migrate deploy

# Start the compilation watcher
npm run build
```

### 3. Translation Engine Setup
The translation engine uses Python's FastStream and LangChain libraries for low-latency transformation processing:
```bash
# Navigate to translator path
cd ../translator

# Setup python virtual env
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Start the translator service
python main.py
```

---

## Verification & Troubleshooting

### Diagnostic Tests
To verify external API accessibility through the EACH gateway, execute the following dry-run check:
```bash
curl -X POST http://localhost:8080/api/v1/system/diagnostics \
  -H "Authorization: Bearer <your-admin-token>" \
  -H "Content-Type: application/json" \
  -d '{"test_models": ["openai/gpt-4o", "anthropic/claude-3-5-sonnet"]}'
```

**Successful Output:**
```json
{
  "status": "success",
  "diagnostics": {
    "openai": { "status": "reachable", "latency_ms": 142 },
    "anthropic": { "status": "reachable", "latency_ms": 195 }
  }
}
```

### Common Issues

#### Issue 1: Connection Refused from Redis
*   **Symptom:** Core logs output `Error: Redis connection failed`.
*   **Resolution:** Verify Redis is bound to `0.0.0.0` or running inside the same Docker bridge network. For bare-metal, ensure your `.env` lists `REDIS_URL=redis://127.0.0.1:6379`.

#### Issue 2: GCP Service Account Credentials Missing
*   **Symptom:** Gemini adapter outputs `Could not load Application Default Credentials`.
*   **Resolution:** Ensure your JSON service account key file is correctly mounted in Docker, or provide `GEMINI_API_KEY` directly as an environment variable in the `.env` file.
```

---

## Artifact 3: User & Developer Guide (USER_GUIDE.md)

```markdown
# User & Developer Guide

This guide introduces the core concepts of EACH and provides step-by-step instructions on designing, monitoring, and debugging cross-vendor AI agent workflows.

---

## Core Concepts

To build multi-agent workflows with EACH, you must understand three key primitives:

### 1. Unified Agent Communication Protocol (UACP)
EACH wraps different APIs behind a standard model. Individual models no longer receive direct JSON requests with their own distinct key names. Instead, they interact via standardized envelopes containing explicit intention statements, context boundaries, schema-compliant system prompts, and collaborative message logs.

### 2. The Session
A session is an isolated transactional instance representing a single workspace where several registered agents interact. Sessions have discrete boundaries, budgets (in USD), and validation policies.

### 3. Agent Roles and Rules
*   **Initiator:** The agent responsible for decomposing the user prompt into sub-tasks.
*   **Collaborator:** Specialized agents (e.g., Code Analyst, Security Auditor) that receive sub-tasks, execute tool integrations, and reply to the initiator.
*   **Mediator (The EACH Engine):** Monitors communication logs, resolves format schemas, handles model timeouts, and arbitrates disputes or loop deadlocks.

---

## Walkthrough: Designing a Cross-Vendor Contract Review Workflow

In this tutorial, we will build a workflow containing three different agents from three different vendors working collaboratively to review an enterprise vendor contract:

1.  **Drafting Agent (OpenAI GPT-4o):** Drafts contract provisions.
2.  **Compliance Auditor (Anthropic Claude 3.5 Sonnet):** Evaluates provisions against regulatory criteria.
3.  **Risk Assessor (Google Gemini 1.5 Pro):** Scores financial risk and updates dynamic variables.

```
                  ┌─────────────────────────────────┐
                  │          USER PROMPT            │
                  │   "Draft & audit SLA clause"    │
                  └────────────────┬────────────────┘
                                   │
                                   ▼
                   ┌───────────────────────────────┐
                   │    Initiator (GPT-4o)         │
                   │    Drafts the initial clause  │
                   └───────────────┬───────────────┘
                                   │
                     (UACP Envelope - Message 1)
                                   ▼
                   ┌───────────────────────────────┐
                   │   Collaborator (Claude 3.5)   │
                   │   Audits clauses & references │
                   └───────────────┬───────────────┘
                                   │
                     (UACP Envelope - Message 2)
                                   ▼
                   ┌───────────────────────────────┐
                   │   Collaborator (Gemini 1.5)   │
                   │   Reviews financial risks     │
                   └───────────────┬───────────────┘
                                   │
                     (UACP Envelope - Message 3)
                                   ▼
                  ┌─────────────────────────────────┐
                  │        Finalized Output         │
                  │   Consensus Reached & Verified  │
                  └─────────────────────────────────┘
```

### Step 1: Register Your Agents
First, we must register each agent dynamically within our system. This tells the EACH core how to route messages, what adapters to apply, and their defined system contexts.

Submit this payload to the dynamic registration endpoint:

```bash
curl -X POST http://localhost:8080/api/v1/agents/register \
  -H "Authorization: Bearer <your-api-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "draft-agent-openai",
    "display_name": "Contract Drafter Pro",
    "vendor": "openai",
    "model_name": "gpt-4o",
    "capabilities": ["text-generation", "json-output"],
    "system_instruction": "You are a senior legal counsel specialized in software service contract drafting. Generate structured clauses.",
    "routing_rules": {
      "temperature": 0.2,
      "max_tokens": 1500
    }
  }'
```

Repeat this step for the compliance auditor and the risk assessor, replacing the parameters:

*   For the auditor: Use `agent_id: "compliance-auditor-anthropic"`, `vendor: "anthropic"`, and `model_name: "claude-3-5-sonnet"`.
*   For the risk assessor: Use `agent_id: "risk-assessor-gemini"`, `vendor: "google"`, and `model_name: "gemini-1.5-pro"`.

---

### Step 2: Initialize a Collaborative Session
Now, trigger a collaborative session that orchestrates an interaction between these three registered agents. We will provide a schema and execution DAG describing how they must collaborate.

```bash
curl -X POST http://localhost:8080/api/v1/sessions \
  -H "Authorization: Bearer <your-api-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "session_name": "SLA-Audit-Workflow-099",
    "max_cost_limit": 1.50,
    "agents": [
      "draft-agent-openai",
      "compliance-auditor-anthropic",
      "risk-assessor-gemini"
    ],
    "execution_dag": {
      "start": "draft-agent-openai",
      "transitions": {
        "draft-agent-openai": "compliance-auditor-anthropic",
        "compliance-auditor-anthropic": "risk-assessor-gemini",
        "risk-assessor-gemini": "consensus_eval"
      }
    },
    "initial_prompt": "Draft a Service Level Agreement (SLA) clause with 99.99% availability requirements, outline penalties for violation, check it against global GDPR compliance rules, and evaluate the financial risk of up to 10% refund penalty structure."
  }'
```

---

### Step 3: Monitor Real-Time Orchestration
As the engines exchange structured messages, you can open a streaming web socket to observe the internal translation layer at work:

```bash
# Connect using any WS command line client or inspect via the EACH Admin Dashboard
wscat -c ws://localhost:8080/api/v1/sessions/SLA-Audit-Workflow-099/stream
```

**Sample Live Stream Frame:**
```json
{
  "event": "uacp_message_transition",
  "from_agent": "draft-agent-openai",
  "to_agent": "compliance-auditor-anthropic",
  "translation_stats": {
    "input_tokens": 582,
    "translated_tokens": 612,
    "adapted_format": "xml_payload_block"
  },
  "payload": {
    "message": "<clause_draft>Availability SLA shall match 99.99%...</clause_draft>",
    "instruction": "Evaluate the clause draft against regulatory compliance standards and provide explicit modification markers where required."
  }
}
```

---

## Utilizing the Admin Dashboard

The EACH engine provides an out-of-the-box browser interface available at `http://localhost:8080/dashboard`.

```
┌────────────────────────────────────────────────────────────────────────┐
│ EACH ADMIN DASHBOARD                    [Status: ACTIVE] [Total Sessions: 12]│
├────────────────────────────────────────────────────────────────────────┤
│ SESSION RUNNING: SLA-Audit-Workflow-099                                │
│                                                                        │
│  [openai/gpt-4o] ──► TRANSLATING (to XML) ──► [anthropic/claude-3-5]   │
│       │                                                │               │
│       └──(Cost: $0.012)                           (Cost: $0.035)       │
│                                                                        │
├────────────────────────────────────────────────────────────────────────┤
│ AGENT WORKPOOL HEALTH STATUS                                           │
│  • draft-agent-openai         [ONLINE] [Latency: 110ms] [Err Rate: 0%]  │
│  • compliance-auditor-anthropic [ONLINE] [Latency: 190ms] [Err Rate: 0%]  │
│  • risk-assessor-gemini       [ONLINE] [Latency: 210ms] [Err Rate: 1%]  │
└────────────────────────────────────────────────────────────────────────┘
```

1.  **Dashboard Home:** Displays live metrics: aggregated cross-vendor API billing, active multi-agent session throughput, and error rates.
2.  **Session Visualizer:** Click on any session ID to view a real-time graph of active agent-to-agent negotiations, input/output structures, and visual prompt diffs.
3.  **Conflict Resolution Console:** If agents enter a recursive feedback loop (e.g., Agent A constantly rejects Agent B's formatting corrections), the system triggers a warning. Administrators can manually inject a resolution prompt or break the loop via the interactive terminal interface.
```

---

## Artifact 4: API Documentation (API_REF.md)

```markdown
# API Reference Manual

**Base URL:** `/api/v1`

---

## Authentication
All API calls must include a JSON Web Token (JWT) in the HTTP header:

```http
Authorization: Bearer <your-access-jwt-token>
```

---

## 1. Sessions API

### Create Session
Create a new collaborative session workspace utilizing a specified array of vendor-agnostic agents and an execution logic flow.

*   **Endpoint:** `POST /sessions`
*   **Content-Type:** `application/json`

#### Request Body
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `session_name` | String | Yes | Unique reference identifier for the workflow session. |
| `max_cost_limit` | Float | Yes | Maximum budget allotted to this session in USD before auto-kill. |
| `agents` | Array[String] | Yes | Ordered array of registered Agent IDs participating in the task. |
| `execution_dag` | Object | Yes | Flow structure detailing state transitions between agents. |
| `initial_prompt` | String | Yes | Input task payload for the starting agent to evaluate. |

```json
{
  "session_name": "financial-projection-72",
  "max_cost_limit": 2.50,
  "agents": ["agent-gpt4", "agent-claude35"],
  "execution_dag": {
    "start": "agent-gpt4",
    "transitions": {
      "agent-gpt4": "agent-claude35",
      "agent-claude35": "completed"
    }
  },
  "initial_prompt": "Project Q4 cloud spend given standard historical 12% scale factors."
}
```

#### Responses

##### `201 Created`
```json
{
  "success": true,
  "session_id": "sess_89f07a9c-072d-4bf8-b570-ea8db707b980",
  "status": "initialized",
  "created_at": "2026-03-31T20:15:00Z"
}
```

##### `400 Bad Request`
```json
{
  "error": "INSUFFICIENT_FUNDS_OR_BUDGET_TOO_LOW",
  "message": "The calculated worst-case cost boundary exceeds maximum dynamic budget of $2.50."
}
```

---

### Get Session Status
Returns the state machine progress, variables, dynamic graph details, and costs.

*   **Endpoint:** `GET /sessions/{session_id}`

#### Responses

##### `200 OK`
```json
{
  "session_id": "sess_89f07a9c-072d-4bf8-b570-ea8db707b980",
  "status": "running",
  "current_active_agent": "agent-claude35",
  "accumulated_cost_usd": 0.428,
  "message_count": 2,
  "execution_dag": {
    "start": "agent-gpt4",
    "transitions": {
      "agent-gpt4": "agent-claude35",
      "agent-claude35": "completed"
    }
  }
}
```

---

## 2. Dynamic Agent Registry API

### Register Agent Adapter
Allows live onboarding of custom agent profiles connected to OpenAI, Anthropic, or proprietary configurations.

*   **Endpoint:** `POST /agents/register`

#### Request Body
```json
{
  "agent_id": "enterprise-legal-claude",
  "display_name": "Claude-Legalist",
  "vendor": "anthropic",
  "model_name": "claude-3-5-sonnet",
  "capabilities": ["contract-analysis", "risk-evaluation"],
  "system_instruction": "Evaluate the target legal structure and check compatibility with EU-U.S. Data Privacy Framework.",
  "routing_rules": {
    "temperature": 0.0,
    "max_tokens": 4000
  }
}
```

#### Responses

##### `200 OK`
```json
{
  "agent_id": "enterprise-legal-claude",
  "status": "registered",
  "endpoint_route": "/api/v1/agents/enterprise-legal-claude"
}
```

---

## 3. Real-Time Streaming (WebSocket)

For low-latency tracing of inter-agent handshakes, system state-machine transitions, and dynamic translation outputs, open a persistent WebSocket path connection.

*   **Path:** `WS /sessions/{session_id}/stream`
*   **Header Requirements:** Include your auth token in query parameters: `ws://localhost:8080/api/v1/sessions/sess_1/stream?token=<jwt-token>`

### Event Payload Schema Structures

#### Event: `agent_transition`
Fired when the mediator handoff is triggered, transitioning ownership to the next agent in the execution sequence.
```json
{
  "event": "agent_transition",
  "timestamp": "2026-03-31T20:15:32.105Z",
  "data": {
    "source_agent": "agent-gpt4",
    "target_agent": "agent-claude35",
    "transition_type": "dag_routing",
    "payload_bytes": 1404
  }
}
```

#### Event: `agent_translation_completed`
Fired when the EACH semantic framework completes context adaptation (e.g., transforming tool definitions from OpenAI schemas to Anthropic formats).
```json
{
  "event": "agent_translation_completed",
  "timestamp": "2026-03-31T20:15:32.410Z",
  "data": {
    "translation_duration_ms": 112,
    "adaptation_strategy_applied": "structured_schema_v2",
    "input": {
      "format": "openai_tool_call"
    },
    "output": {
      "format": "anthropic_xml_tool_call"
    }
  }
}
```

#### Event: `guardrail_violation`
Fired if an agent attempts to route payload containing restricted variables, PII, or insecure execution instructions.
```json
{
  "event": "guardrail_violation",
  "timestamp": "2026-03-31T20:15:45.920Z",
  "data": {
    "triggered_by": "agent-claude35",
    "violation_type": "pii_leak",
    "action_taken": "masked_and_redacted",
    "offending_tokens": "[ssn_redacted]"
  }
}
```
```

---

## Artifact 5: Production Deployment Guide (DEPLOYMENT.md)

```markdown
# Production Deployment Guide

This guide walks through deploying the Enterprise AI Collaboration Hub (EACH) to production environments using Kubernetes (EKS, GKE, or AKS) and securing access to external vendor endpoints.

---

## Production Topology Architecture

In a production environment, EACH is deployed across highly-available multi-availability zone (Multi-AZ) configurations. External API connections are brokered through dedicated outbound NAT gateways with static egress IPs for vendor-side whitelisting.

```
                         [ Internet User / Dashboard ]
                                       │
                                       ▼
                            [ Ingress Controller ]
                                       │
                      ┌────────────────┴────────────────┐
                      ▼                                 ▼
           [ EACH Core Service Pod ]         [ EACH Core Service Pod ]
                (Replica 1)                       (Replica 2)
                      │                                 │
         ┌────────────┴───────────┬─────────────────────┼────────────┐
         ▼                        ▼                     ▼            ▼
   [ PostgreSQL ]           [ Redis Master ]      [ Redis Replica ]  │
   (State DB)               (Cache / PubSub)      (Read Replicas)    │
                                                                     │
                                                                     ▼
                                                          [ Outbound NAT Gateway ]
                                                                     │
                                                    ┌────────────────┴────────────────┐
                                                    ▼                                 ▼
                                            [ OpenAI Endpoints ]            [ Anthropic Endpoints ]
```

---

## Kubernetes Deployment Configurations

The configuration below leverages standard deployments, configurations, and internal service load-balancers to manage scalable runtimes.

### 1. ConfigMap Configuration (`each-configmap.yaml`)
Create this config block to manage centralized variable setups across the container pods:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: each-config
  namespace: each-production
data:
  NODE_ENV: "production"
  LOG_LEVEL: "info"
  PORT: "8080"
  ENABLE_PII_MASKING: "true"
  REDIS_SSL: "true"
```

---

### 2. Secrets Management Integration
We recommend configuring HashiCorp Vault, AWS Secrets Manager, or Google Secret Manager via the Kubernetes Secrets Store CSI Driver. If storing keys locally as standard Kubernetes Secret structures, base64 encode and inject via standard environment values:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: each-vendor-credentials
  namespace: each-production
type: Opaque
data:
  # Echo 'sk-...' | base64
  OPENAI_API_KEY: c2stcHJvai1YWFhYWFhY...
  ANTHROPIC_API_KEY: c2stYW50LWFwaTAzLVhY...
  DATABASE_URL: cG9zdGdyZXNxbDovL2VhY2g...
```

---

### 3. EACH Core App Service Deployment (`each-deployment.yaml`)
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: each-core
  namespace: each-production
  labels:
    app: each-core
spec:
  replicas: 3
  selector:
    matchLabels:
      app: each-core
  template:
    metadata:
      labels:
        app: each-core
    spec:
      containers:
      - name: core-engine
        image: enterpriseai/each-core:1.4.2
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 8080
        envFrom:
        - configMapRef:
            name: each-config
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: each-vendor-credentials
              key: OPENAI_API_KEY
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: each-vendor-credentials
              key: ANTHROPIC_API_KEY
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: each-vendor-credentials
              key: DATABASE_URL
        resources:
          limits:
            cpu: "2"
            memory: 4Gi
          requests:
            cpu: "500m"
            memory: 1Gi
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 15
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 5
```

---

## Security Framework & Network Hardening

### NetworkPolicies
Lock down ingress/egress network vectors. Ensure core agent engines can talk only to:
1.  Authorized Redis instances.
2.  Authorized Postgres database engines.
3.  The public internet via defined NAT blocks (for API call execution).

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: limit-db-access
  namespace: each-production
spec:
  podSelector:
    matchLabels:
      app: postgres
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: each-core
    ports:
    - protocol: TCP
      port: 5432
```

---

## Observability & Prometheus Monitoring

EACH exports OpenTelemetry metrics over standard paths on port `9090/metrics`.

### Key Metrics to Monitor

| Metric Name | Type | Description | Alert Condition |
| :--- | :--- | :--- | :--- |
| `each_session_errors_total` | Counter | Total execution pipeline session failures. | `rate(each_session_errors_total[5m]) > 1` |
| `each_agent_call_duration_seconds` | Histogram | Latency (seconds) per model API roundtrip. | `histogram_quantile(0.95, each_agent_call_duration_seconds) > 15.0` |
| `each_active_sessions_count` | Gauge | Active multi-agent sessions concurrently run. | Info Metric (Useful for auto-scaling triggers) |
| `each_budget_cap_exceeded_total` | Counter | Total operations blocked by budget safety guardrails. | Alert if escalating rapidly (indicates misconfigurations) |

### Grafana Dashboard Setup
1.  Import community dashboard template configuration reference: `config/grafana/dashboard-v1.json`.
2.  Add dynamic panel trackers for Model Budget Allocation (visualizes spend breakdown: Anthropic vs. OpenAI vs. Google).
3.  Define dynamic alert hooks route direct integrations to PagerDuty or Slack if a specific agent adapter rate-limiting error code (`429`) spikes above acceptable operational thresholds.
```