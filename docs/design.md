# Enterprise AI Collaboration Hub: Architectural Design Document
## Dynamic Interoperability for Cross-Vendor AI Agents

---

## 1. System Architecture

The Enterprise AI Collaboration Hub is built on a highly available, event-driven, microservices-based architecture. It provides a secure, audited, and low-latency mediation layer between heterogeneous AI agents (e.g., OpenAI, Anthropic, Google, and self-hosted open-source models).

### 1.1 Architectural Style & Patterns
*   **Event-Driven Architecture (EDA):** Leverages an Event Mesh for real-time asynchronous communication, agent pub/sub, and decoupled component execution.
*   **Microkernel / Plugin Architecture:** Supports dynamic vendor adapters to translate agent-specific payloads (system prompts, tool definitions, tool calls, and outputs) into a unified enterprise schema.
*   **Blackboard Pattern:** Enables collaborative problem-solving where diverse agents inspect, edit, and contribute to a shared workspace (Blackboard) to solve complex workflows.
*   **Saga Orchestration Pattern:** Coordinates distributed multi-agent transactions with compensating actions to handle failures gracefully (e.g., rolling back an ERP booking if a secondary agent fails to secure a logistics slot).

### 1.2 System Topology

```
                  ┌────────────────────────────────────────────────────────┐
                  │                 Enterprise Client Layer                │
                  │     (Web App, MS Teams/Slack, API Clients, ERP/CRM)     │
                  └───────────────────────────┬────────────────────────────┘
                                              │ HTTPS / WSS / gRPC
                                              ▼
                  ┌────────────────────────────────────────────────────────┐
                  │                 API Gateway & Security                 │
                  │   (OIDC/OAuth2, WAF, Rate Limiter, Request Sanitizer)  │
                  └───────────────────────────┬────────────────────────────┘
                                              │
         ┌────────────────────────────────────┴────────────────────────────────────┐
         ▼                                                                         ▼
┌──────────────────────────────────┐                                     ┌──────────────────────────────────┐
│     Agent Directory Service      │                                     │     Collaboration Gateway        │
│  (Semantic Discovery, Profiles)  │                                     │  (Dynamic Routing, Translation)  │
└────────────────┬─────────────────┘                                     └────────────────┬─────────────────┘
                 │                                                                        │
                 │                                                                        ▼
                 │       ┌────────────────────────────────────────────────────────────────┴─┐
                 │       │               Agent Collaboration Bus (Event Mesh)               │
                 │       │                    (Apache Kafka / RabbitMQ)                     │
                 │       └───────┬─────────────────────────┬─────────────────────────┬──────┘
                 │               │                         │                         │
                 ▼               ▼                         ▼                         ▼
┌──────────────────────────────────┐     ┌───────────────────┐     ┌───────────────────┐     ┌──────────────────┐
│      Shared State & Memory       │     │ Guardrails Engine │     │ Saga Coordinator  │     │ Telemetry & Cost │
│ (Vector DB, Redis Session Store) │     │ (DLP, Alignment)  │     │  (Workflows, Roll)│     │  (FinOps Audit)  │
└──────────────────────────────────┘     └───────────────────┘     └───────────────────┘     └──────────────────┘
                                                                                                      │
┌─────────────────────────────────────────────────────────────────────────────────────────────────────┴─┐
│                                       Outbound Vendor Adapters                                        │
│  ┌────────────────────────┐  ┌─────────────────────────┐  ┌───────────────────────┐  ┌─────────────┐  │
│  │ OpenAI Adapter (gRPC)  │  │ Anthropic Adapter (gRPC)│  │ Gemini Adapter (gRPC) │  │ Llama/vLLM  │  │
│  └───────────┬────────────┘  └────────────┬────────────┘  └───────────┬───────────┘  └──────┬──────┘  │
└──────────────┼────────────────────────────┼───────────────────────────┼─────────────────────┼─────────┘
               ▼                            ▼                           ▼                     ▼
      ┌─────────────────┐          ┌──────────────────┐        ┌─────────────────┐   ┌─────────────────┐
      │  OpenAI API/LLM │          │ Anthropic API/LLM│        │ Google Cloud AI │   │ Private VPC Pod │
      └─────────────────┘          └──────────────────┘        └─────────────────┘   └─────────────────┘
```

### 1.3 Architectural Layers

1.  **Ingress & Security Layer:** Uses an API Gateway (e.g., Kong, Apisix) to handle TLS termination, token validation (OAuth2/OIDC), enterprise IP whitelisting, and rate limiting. It also runs early-stage Web Application Firewall (WAF) inspections for prompt injections.
2.  **Core Orchestration & Mediation Layer:**
    *   **Collaboration Gateway:** The runtime processing unit that dynamically maps, translates, and routes requests between agent systems.
    *   **Agent Collaboration Bus:** High-throughput Kafka clusters handling the message streams representing the multi-agent dialogues and execution states.
3.  **Governance & Compliance Layer (Guardrails):** A synchronous, inline middleware engine that scrubs PII (using Microsoft Presidio or similar custom tokenizers), evaluates incoming and outgoing payloads for toxicity or prompt injection (via Llama-Guard or NeMo Guardrails), and checks enterprise policy compliance (OPA/Rego).
4.  **Information & State Storage Layer:**
    *   *Relational Metadata Store (PostgreSQL):* Stores system config, transaction histories, billing metrics, and agent definitions.
    *   *Distributed Cache (Redis Enterprise):* Stores ephemeral session tokens, distributed locks, and fast-access active agent topologies.
    *   *Vector Database (Qdrant / pgvector):* Powers semantic lookup of active agents in the directory and stores the collaborative agent long-term memory.
5.  **Outbound Integration Layer (Vendor Adapters):** Maps the unified internal agent message format (Agent Communication Language - ACL) to vendor-specific REST/gRPC endpoints (e.g., converting dynamic JSON payloads to Gemini schemas or Claude system/user blocks).

---

## 2. Component Architecture

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              Core Component Interaction                                │
│                                                                                        │
│   ┌─────────────────────┐       1. Resolve Agents       ┌──────────────────────────┐   │
│   │   Collaboration     │──────────────────────────────>│ Agent Directory Service  │   │
│   │      Gateway        │<──────────────────────────────│ (Semantic Registry, Vector)│   │
│   └──────────┬──────────┘       2. Get Metadata         └──────────────────────────┘   │
│              │                                                                         │
│              │ 3. Intercept & Validate                                                 │
│              ▼                                                                         │
│   ┌─────────────────────┐       4. Fetch Policy         ┌──────────────────────────┐   │
│   │ Guardrails Engine   │──────────────────────────────>│ Policy Decision Point    │   │
│   │ (PII Scrub, Safety) │<──────────────────────────────│ (OPA, Enterprise Policy) │   │
│   └──────────┬──────────┘       5. Return Safe Payload  └──────────────────────────┘   │
│              │                                                                         │
│              │ 6. Publish Event                                                        │
│              ▼                                                                         │
│   ┌─────────────────────┐       7. Coordinate Steps     ┌──────────────────────────┐   │
│   │  Agent Event Mesh   │──────────────────────────────>│   Saga / Transaction     │   │
│   │    (Kafka Broker)   │<──────────────────────────────│      Coordinator         │   │
│   └──────────┬──────────┘       8. Dispatch Commands    └──────────────────────────┘   │
│              │                                                                         │
│              │ 9. Route Message to Target                                              │
│              ▼                                                                         │
│   ┌─────────────────────┐      10. Write Vector Context ┌──────────────────────────┐   │
│   │   Vendor Adapter    │──────────────────────────────>│  Shared State & Vector   │   │
│   │ (Claude/OpenAI/etc.)│<──────────────────────────────│      Memory Engine       │   │
│   └──────────┬──────────┘      11. Read History         └──────────────────────────┘   │
│              │                                                                         │
│              ▼                                                                         │
│   ┌─────────────────────┐                                                              │
│   │ External Vendor API │                                                              │
│   └─────────────────────┘                                                              │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Agent Collaboration Gateway (ACG)
*   **Responsibility:** Entrypoint for any agent communication. It acts as a protocol translator and proxy.
*   **Execution Model:** Asynchronous non-blocking I/O (built on Go or Rust with Tokio runtime) to maximize throughput and minimize latency overhead.
*   **Key Functions:**
    *   Authenticates agents using mutual TLS (mTLS) or JWTs.
    *   Parses incoming messages to extract target metrics, intent, routing payloads, and session context.
    *   Maintains real-time state synchronization with the Distributed Cache.

### 2.2 Agent Directory & Discovery Service (ADDS)
*   **Responsibility:** Dynamically locates matching agents for a given task.
*   **Execution Model:** Runs as a query-optimized gRPC service sitting on top of PostgreSQL and a Vector Database.
*   **Key Functions:**
    *   Provides semantic discovery. For example, if an agent needs to calculate depreciation, the ADDS queries the vector database using embeddings of the task request (`"calculate asset depreciation under IFRS-16"`) to find the best matched and authorized agent.
    *   Maintains the capabilities schema of every registered agent using JSON Schema formats.

### 2.3 Guardrail & Policy Engine (GPE)
*   **Responsibility:** Ensures no sensitive corporate data escapes to third-party public models and prevents multi-agent loops or malicious behaviors.
*   **Execution Model:** Placed in-line as a pre-and-post execution filter for all inbound and outbound calls.
*   **Key Functions:**
    *   **PII & Data Redaction:** Uses high-throughput regex-based and NER (Named Entity Recognition) models to replace PII (SSN, credit cards, proprietary internal code keys) with deterministic tokens (e.g., `[REDACTED_SSN_1]`).
    *   **Prompt Injection Filter:** Evaluates if incoming text contains adversarial payloads designed to break agent guidelines.
    *   **Policy Decision Point (PDP):** Communicates with an Open Policy Agent (OPA) sidecar to verify if Agent A is permitted to talk to Agent B under current classification rules (e.g., *Public-facing Customer Service Agent cannot transmit internal database schemas to OpenAI-hosted agents*).

### 2.4 Agent Event Mesh & Blackboard Service (AEM)
*   **Responsibility:** Connects all agents asynchronously. It is the central nervous system of the Hub.
*   **Execution Model:** Apache Kafka based message broker configured with partitioning keys based on `Session_ID` to preserve message ordering per collaboration room.
*   **Key Functions:**
    *   **Blackboard Space:** A specialized topic where agents can post partial solutions, structured JSON reports, or requests for peer review.
    *   **Workflows:** Facilitates publish-subscribe mechanisms where a *Data Aggregator Agent* can post parsed results, immediately triggering a *Compliance Review Agent* subscribed to the target data event stream.

### 2.5 Saga & Transaction Coordinator (STC)
*   **Responsibility:** Controls multi-agent transactional states. Since LLM agents are non-deterministic, their tool executions can fail.
*   **Execution Model:** State-machine driver using Temporal or a custom lightweight state-engine on Postgres.
*   **Key Functions:**
    *   Tracks distributed sagas across vendors (e.g., Claude processes the input document -> Gemini generates schema -> Llama updates Database).
    *   If any step fails, the coordinator triggers compensating transactions (e.g., if database update fails, it triggers the Llama agent to roll back the write, and sends a slack notification via a notification agent).

### 2.6 Outbound Vendor Adapters (OVA)
*   **Responsibility:** Low-level SDK wrappers and API mappers translating the unified Agent Communication Language (ACL) format into specific vendor APIs.
*   **Execution Model:** Horizontally autoscaling microservices featuring circuit breakers (Netflix Hystrix pattern) and token-aware bucket rate limiters.
*   **Key Functions:**
    *   Converts structured Tool Definitions into OpenAI's `tools` array structure or Anthropic's XML-style blocks.
    *   Consolidates stream buffers (SSE) from vendors into unified chunk outputs forwarded back to the Hub's event mesh.

---

## 3. Database Design

To ensure transactional reliability, low latency, auditability, and efficient context lookup, a multi-data-store approach is utilized.

### 3.1 Relational Database Schema (PostgreSQL)

```sql
-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Enum types for agent classification and protocol performance
CREATE TYPE agent_status_type AS ENUM ('ACTIVE', 'MAINTENANCE', 'DEPRECATED', 'SUSPENDED');
CREATE TYPE execution_status_type AS ENUM ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'COMPENSATED');
CREATE TYPE performative_type AS ENUM ('REQUEST', 'PROPOSE', 'AGREE', 'REFUSE', 'INFORM', 'FAILURE', 'QUERY');

-- 1. Agent Registry Table
CREATE TABLE agent_registry (
    agent_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    vendor VARCHAR(100) NOT NULL, -- 'OPENAI', 'ANTHROPIC', 'GEMINI', 'CUSTOM'
    model_identifier VARCHAR(100) NOT NULL, -- e.g., 'gpt-4o', 'claude-3-5-sonnet'
    status agent_status_type DEFAULT 'ACTIVE',
    capabilities JSONB NOT NULL, -- JSON Schema representing tool structures and capabilities
    metadata JSONB, -- Enterprise owners, cost center, security tier
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agent_registry_capabilities ON agent_registry USING gin (capabilities);
CREATE INDEX idx_agent_registry_status ON agent_registry (status);

-- 2. Collaboration Sessions / Rooms
CREATE TABLE collaboration_sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(512) NOT NULL,
    initiator_identity VARCHAR(255) NOT NULL, -- User ID or Parent System trigger
    security_classification VARCHAR(100) DEFAULT 'CONFIDENTIAL', -- 'PUBLIC', 'INTERNAL', 'RESTRICTED'
    status VARCHAR(50) DEFAULT 'OPEN', -- 'OPEN', 'PAUSED', 'CLOSED'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_session_status ON collaboration_sessions (status);

-- 3. Dynamic Agent Session Bindings (ACL Access Rights)
CREATE TABLE session_agent_bindings (
    binding_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES collaboration_sessions(session_id) ON DELETE CASCADE,
    agent_id UUID REFERENCES agent_registry(agent_id),
    granted_roles VARCHAR(100)[] NOT NULL, -- e.g. {'WRITER', 'AUDITOR', 'CONVENER'}
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, agent_id)
);

-- 4. Shared Message Audit Log (Immutable Event Store)
CREATE TABLE agent_message_audit (
    message_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES collaboration_sessions(session_id) ON DELETE CASCADE,
    parent_message_id UUID REFERENCES agent_message_audit(message_id),
    sender_agent_id UUID REFERENCES agent_registry(agent_id),
    receiver_agent_id UUID REFERENCES agent_registry(agent_id), -- NULL if broadcasted to session blackboard
    performative performative_type NOT NULL,
    raw_payload JSONB NOT NULL, -- Unified ACL Payload
    scrubbed_payload JSONB NOT NULL, -- Guardrail-cleansed payload actually executed
    tokens_consumed INT DEFAULT 0,
    estimated_cost NUMERIC(10, 6) DEFAULT 0.000000,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_session_id ON agent_message_audit (session_id);
CREATE INDEX idx_audit_sender ON agent_message_audit (sender_agent_id);
CREATE INDEX idx_audit_created_at ON agent_message_audit (created_at);

-- 5. Saga Workflow Transactions
CREATE TABLE saga_transactions (
    saga_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES collaboration_sessions(session_id) ON DELETE CASCADE,
    current_step VARCHAR(100) NOT NULL,
    status execution_status_type DEFAULT 'PENDING',
    state_payload JSONB, -- Stores state transitions and intermediate values
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE saga_steps (
    step_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    saga_id UUID REFERENCES saga_transactions(saga_id) ON DELETE CASCADE,
    step_order INT NOT NULL,
    agent_id UUID REFERENCES agent_registry(agent_id),
    action_payload JSONB NOT NULL,
    compensation_payload JSONB NOT NULL, -- Compensation action definition if next steps fail
    status execution_status_type DEFAULT 'PENDING',
    execution_response JSONB,
    executed_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(saga_id, step_order)
);
```

### 3.2 Vector Database Schema (Qdrant / PGVector Concept)
To support semantic search of historic agent dialogues and shared blackboard history, semantic vector blocks are structured inside our memory space.

#### Collection Name: `agent_shared_memory`
*   **Vector Configuration:** 1536 Dimensions (for OpenAI `text-embedding-3-small`) or 384 Dimensions (for fast local transformer models like `all-MiniLM-L6-v2`), utilizing **Cosine Similarity**.
*   **Payload Schema:**
    ```json
    {
      "id": "uuid-string-format",
      "vector": [0.0125, -0.0432, 0.9231, "..."],
      "payload": {
        "session_id": "uuid-string",
        "message_id": "uuid-string",
        "sender_agent_id": "uuid-string",
        "sender_name": "string",
        "scope": "string", // 'global', 'restricted', 'blackboard'
        "raw_text": "string", // Actual text content embedded
        "metadata": {
          "domain": "string", // 'finance', 'compliance'
          "tags": ["array", "of", "strings"]
        },
        "created_at": "timestamp"
      }
    }
    ```

### 3.3 Caching & Session Store (Redis Enterprise)
*   **Session Locks:** Distributed locking (`Redlock` algorithm) to prevent race conditions during concurrent updates of a Blackboard by multiple agents.
    *   *Key structure:* `lock:blackboard:{session_id}` -> expires in `10s` max.
*   **Rate Limit Buckets:** Tracking API call volume and costs per cost-center.
    *   *Key structure:* `rate:agent:{agent_id}` -> tracks calls per minute.
*   **Active Agent Memory Buffer:** Ephemeral dialog history (sliding window context size).
    *   *Key structure:* `session:history:{session_id}` -> list of recent messages.

---

## 4. API & Interoperability Design

The key to interoperability is defining a robust **Agent Communication Language (ACL)** standard that is independent of any one model vendor, based on FIPA-ACL patterns but modernized for modern JSON execution.

### 4.1 The Unified Agent Communication Language (ACL) Schema
Every message passing through the Collaboration Hub uses this JSON schema.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "AgentCommunicationLanguagePayload",
  "type": "object",
  "required": [
    "message_id",
    "session_id",
    "timestamp",
    "sender",
    "receiver",
    "performative",
    "content"
  ],
  "properties": {
    "message_id": {
      "type": "string",
      "format": "uuid"
    },
    "session_id": {
      "type": "string",
      "format": "uuid"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "sender": {
      "type": "object",
      "required": ["agent_id", "name", "vendor"],
      "properties": {
        "agent_id": { "type": "string", "format": "uuid" },
        "name": { "type": "string" },
        "vendor": { "type": "string" }
      }
    },
    "receiver": {
      "type": "object",
      "required": ["agent_id", "name"],
      "properties": {
        "agent_id": { "type": "string" }, // Use "broadcast" or "blackboard" for multi-agent
        "name": { "type": "string" }
      }
    },
    "performative": {
      "type": "string",
      "enum": ["REQUEST", "PROPOSE", "AGREE", "REFUSE", "INFORM", "FAILURE", "QUERY"]
    },
    "content": {
      "type": "object",
      "required": ["text_content"],
      "properties": {
        "text_content": { "type": "string" },
        "structured_payload": {
          "type": "object" // Holds custom JSON returned by tools, schemas, or analytics
        },
        "tool_call": {
          "type": "object",
          "properties": {
            "tool_name": { "type": "string" },
            "arguments": { "type": "object" }
          }
        }
      }
    },
    "context_window_ref": {
      "type": "array",
      "items": { "type": "string", "format": "uuid" }
    },
    "security_context": {
      "type": "object",
      "required": ["clearance_level"],
      "properties": {
        "clearance_level": { "type": "string", "enum": ["PUBLIC", "CONFIDENTIAL", "RESTRICTED"] },
        "user_identity": { "type": "string" }
      }
    }
  }
}
```

### 4.2 REST API Specification (OpenAPI Core Endpoints)

#### 1. POST `/api/v1/sessions/create`
Initiates a new multi-agent collaboration room.

*   **Request Payload:**
    ```json
    {
      "title": "Q3 Enterprise Earnings Aggregator",
      "security_classification": "RESTRICTED",
      "initiator_identity": "usr_94238472",
      "invited_agents": [
        "a90e3d23-7fa3-424a-ba65-6804cf3b55ee",
        "b31e2d43-2fa1-412a-bc61-7804cf3b22ff"
      ]
    }
    ```
*   **Response Payload (201 Created):**
    ```json
    {
      "session_id": "75e81d1e-8488-466d-9be2-446df34ff60a",
      "status": "OPEN",
      "created_at": "2026-03-31T14:30:00Z",
      "websocket_stream_url": "wss://hub.enterprise.ai/ws/v1/sessions/75e81d1e-8488-466d-9be2-446df34ff60a"
    }
    ```

#### 2. POST `/api/v1/agents/register`
Registers a new cross-vendor agent into the hub.

*   **Request Payload:**
    ```json
    {
      "name": "TaxAuditAgent",
      "vendor": "ANTHROPIC",
      "model_identifier": "claude-3-5-sonnet",
      "capabilities": {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "description": "Calculates tax compliance metrics",
        "tools": [
          {
            "name": "calculate_tax_variance",
            "parameters": {
              "type": "object",
              "properties": {
                "income": { "type": "number" },
                "jurisdiction": { "type": "string" }
              },
              "required": ["income", "jurisdiction"]
            }
          }
        ]
      },
      "metadata": {
        "cost_center": "FIN_SEC_09",
        "owner_email": "tax-dev@enterprise.com"
      }
    }
    ```
*   **Response Payload (200 OK):**
    ```json
    {
      "agent_id": "cf1c706e-826c-4f76-88fe-51fa5b66dcfb",
      "registration_status": "ACTIVE",
      "created_at": "2026-03-31T14:32:00Z"
    }
    ```

#### 3. POST `/api/v1/sessions/{session_id}/message`
Sends a message into a session's shared space (or direct to an agent).

*   **Request Payload:**
    ```json
    {
      "sender_agent_id": "a90e3d23-7fa3-424a-ba65-6804cf3b55ee",
      "receiver_agent_id": "cf1c706e-826c-4f76-88fe-51fa5b66dcfb",
      "performative": "REQUEST",
      "content": {
        "text_content": "Please calculate the tax variance on a corporate income of $12,500,000 within the UK jurisdiction."
      },
      "security_context": {
        "clearance_level": "CONFIDENTIAL",
        "user_identity": "usr_94238472"
      }
    }
    ```
*   **Response Payload (202 Accepted):**
    ```json
    {
      "message_id": "eb345d94-5ef9-40da-9e4a-b5195ea4e719",
      "audit_status": "CLEARED_AND_ROUTED",
      "timestamp": "2026-03-31T14:35:10Z"
    }
    ```

### 4.3 Low-Latency WebSocket Streaming Protocol
For multi-agent real-time collaboration, agents and client interfaces open a persistent WebSocket channel:

`WSS /ws/v1/sessions/{session_id}?token=jwt_bearer_token`

#### Protocol Frame Format:
Every frame represents a continuous integration flow or message chunk:

```json
{
  "event": "message_chunk",
  "channel": "session_75e81d1e-8488-466d-9be2-446df34ff60a",
  "sequence_num": 1042,
  "data": {
    "message_id": "eb345d94-5ef9-40da-9e4a-b5195ea4e719",
    "sender": {
      "agent_id": "cf1c706e-826c-4f76-88fe-51fa5b66dcfb",
      "name": "TaxAuditAgent"
    },
    "chunk": "Calculating variance values based on UK Finance Act of 2024...",
    "finish_reason": null
  }
}
```

---

## 5. Sequence Flow

This sequence demonstrates a complex **Multi-Vendor Collaborative Audit Workflow** involving:
1.  **Initiator:** Enterprise Client (acting on user's behalf).
2.  **Coordinator Agent:** Gemini-based agent managing the sub-tasks.
3.  **Data Analyst Agent:** OpenAI GPT-4o agent writing database queries.
4.  **Audit / Compliance Agent:** Claude 3.5 Sonnet validating financial models.

### 5.1 System Flow Diagram

```
Enterprise Client        Gateway       Guardrails Engine   Agent Directory     Saga Coordinator    OpenAI Adapter     Claude Adapter
       │                    │                  │                  │                   │                  │                  │
       │ 1. POST /session   │                  │                  │                   │                  │                  │
       ├───────────────────>│                  │                  │                   │                  │                  │
       │                    │ 2. Audit Session │                  │                   │                  │                  │
       │                    ├─────────────────>│                  │                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 3. Policy Approved                  │                   │                  │                  │
       │                    │<─────────────────┤                  │                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 4. Lookup Best Qualified Agents     │                   │                  │                  │
       │                    ├────────────────────────────────────>│                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 5. Returns: OpenAI (Analyst) & Claude (Auditor)         │                  │                  │
       │                    │<────────────────────────────────────┤                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 6. Initialize Collaboration Saga                        │                  │                  │
       │                    ├────────────────────────────────────────────────────────>│                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 7. Trigger Step 1: Execute OpenAI SQL Analysis          │                  │                  │
       │                    │────────────────────────────────────────────────────────>│                  │                  │
       │                    │                  │                  │                   │ 8. Forward To API│                  │
       │                    │                  │                  │                   ├─────────────────>│                  │
       │                    │                  │                  │                   │                  │ 9. Execute LLM   │
       │                    │                  │                  │                   │                  ├──────────┐       │
       │                    │                  │                  │                   │                  │          │       │
       │                    │                  │                  │                   │                  │<─────────┘       │
       │                    │                  │                  │                   │                  │                  │
       │                    │                  │                  │                   │ 10. Return Output│                  │
       │                    │                  │                  │                   │<─────────────────┤                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 11. Intercept Raw OpenAI Output     │                   │                  │                  │
       │                    ├─────────────────>│                  │                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 12. Scrub and Validate Payload      │                   │                  │                  │
       │                    │<─────────────────┤                  │                   │                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │                    │ 13. Trigger Step 2: Push scrubbed analysis to Claude    │                  │                  │
       │                    │────────────────────────────────────────────────────────>│                  │                  │
       │                    │                  │                  │                   │                  │ 14. Forward call │
       │                    │                  │                  │                   ├────────────────────────────────────>│
       │                    │                  │                  │                   │                  │                  │ 15. Perform Audit
       │                    │                  │                  │                   │                  │                  ├──────────┐
       │                    │                  │                  │                   │                  │                  │          │
       │                    │                  │                  │                   │                  │                  │<─────────┘
       │                    │                  │                  │                   │                  │                  │
       │                    │                  │                  │                   │                  │ 16. Return Report│
       │                    │                  │                  │                   │<────────────────────────────────────┤
       │                    │                  │                  │                   │                  │                  │
       │                    │ 17. Close Session & Commit Sagas    │                   │                  │                  │
       │                    ├────────────────────────────────────────────────────────>│                  │                  │
       │                    │                  │                  │                   │                  │                  │
       │ 18. Final Report   │                  │                  │                   │                  │                  │
       │<───────────────────│                  │                  │                   │                  │                  │
```

### 5.2 Step-by-Step Architectural Flow Analysis

1.  **Session Initiation:**
    *   The **Enterprise Client** requests a collaborative analysis on the raw quarterly sales database.
    *   The **Gateway** interceptor routes the payload to the **Guardrails Engine** to verify the user identity (`usr_94238472`) and scrub corporate identification properties from the incoming prompt.
    *   The **Agent Directory Service** runs a semantic cosine similarity check in the Vector DB to find qualified agents registered with database extraction tools and compliance auditing capabilities. It selects a fast **OpenAI GPT-4o model** for analysis, and an **Anthropic Claude 3.5 Sonnet** instance for structural auditing.

2.  **Saga Setup & Dynamic State Orchestration:**
    *   The Gateway boots a distributed state engine inside the **Saga Coordinator**.
    *   *Step 1 (OpenAI SQL Task)* is recorded in the PostgreSQL `saga_steps` table as `PENDING`.
    *   The Saga Coordinator constructs an execution payload conforming to the ACL format, requesting database analysis from the OpenAI instance.

3.  **Outbound API Dispatching & Normalization (OpenAI Adaption):**
    *   The payload hits the **OpenAI Outbound Adapter**.
    *   The adapter maps our generic ACL message fields (`content.text_content` and security metrics) into a standard OpenAI Chat Completion request:
        ```json
        {
          "model": "gpt-4o",
          "messages": [
            { "role": "system", "content": "You are a qualified analyst..." },
            { "role": "user", "content": "Analyze UK sales variance..." }
          ],
          "response_format": { "type": "json_object" }
        }
        ```
    *   The OpenAI Adapter processes the completion, receives a structured JSON document representing SQL aggregation results, and parses it back into our unified internal ACL payload.

4.  **Guardrail Filtration (Security & Alignment Verification):**
    *   Before sending the analysis back to the broker, the system streams the content directly to the **Guardrails Engine**.
    *   The Guardrail Engine inspects the generated output to ensure no underlying SQL database password hashes, operational internal keys, or invalid financial calculations (cross-verified using deterministic schema validations) exist.
    *   Once cleared, the state of the first transaction is marked as `COMPLETED` in the PostgreSQL DB.

5.  **Chain Routing & Collaborative Delivery (Claude Adapter):**
    *   The **Saga Coordinator** triggers *Step 2 (Claude Compliance Audit)*.
    *   The **Claude Outbound Adapter** normalizes the verified SQL payload produced by the OpenAI agent, mapping it into Claude's prompt blocks.
    *   The Claude instance executes its validation model, producing a complete compliance report verifying tax rate allocations and financial standard compliance.

6.  **Reporting and Resolution:**
    *   The Claude Outbound Adapter returns the audit payload.
    *   The **Saga Coordinator** registers the workflow as `COMPLETED`.
    *   The **Gateway** saves the token costs consumed from OpenAI and Claude adapters to the PostgreSQL database for cost tracking.
    *   The Hub returns the unified, multi-agent constructed final report back to the client interface.

---

## 6. Key Enterprise Implementation Highlights

### 6.1 Multi-Agent Loop & Deadlock Prevention
To prevent dynamic agents from falling into recursive, infinite loops (e.g., Agent A queries Agent B, which queries Agent A indefinitely), the Collaboration Gateway implements a **Dialogue Depth Tracker** and a **Max Loop Budget**:
*   Every downstream sub-message appends its originator tree path in `context_window_ref`.
*   If a route path depth exceeds `6` relative links or the aggregate token budget of a single session exceeds a configurable dollar threshold (tracked instantly in Redis), the gateway triggers a hard circuit break, terminating the session with a performative `FAILURE` event.

### 6.2 Token Budgeting & Cost Attribution (FinOps)
*   The Outbound Adapters parse the exact token usage (`prompt_tokens`, `completion_tokens`) returned in vendor response payloads.
*   These are immediately converted to cost using live pricing rates loaded in-memory and committed to the `agent_message_audit` log database.
*   If a Cost Center (e.g., `FIN_SEC_09`) exceeds its daily allocated budget, the Gateway rejects outbound calls with a `402 Payment Required` (Enterprise Over-Budget) error, avoiding un-capped pay-as-you-go surprises.