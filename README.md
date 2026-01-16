Social Intelligence Engine

A backend-driven Social Intelligence Engine that discovers where a company is being discussed on Reddit, scores communities by business relevance, and builds an explainable entity relationship graph with evidence.

This project prioritizes signal over noise, explainability, and robustness under real-world constraints (rate limits, partial data, noisy text).

⸻

🚀 What This Does

Given a company name and domain, the system:
	1.	Discovers relevant Reddit communities
	2.	Scores each community by business value
	3.	Ingests real posts and comments
	4.	Extracts entities from content
	5.	Infers relationships between entities
	6.	Builds a graph with confidence + evidence
	7.	Exposes explainable APIs (not black-box scores)

⸻

🧠 Why This Is Different
	•	Explainable scoring instead of opaque ML output
	•	Evidence-backed graph edges
	•	Defensive ingestion (survives Reddit rate limits)
	•	Composable backend APIs
	•	Designed to scale into async pipelines and ML-based inference

⸻

🏗 Architecture Overview

Backend
	•	FastAPI
	•	SQLAlchemy ORM
	•	PostgreSQL
	•	Dockerized services

Core Data Model
	•	Company → Target being analyzed
	•	Subreddit → Candidate communities
	•	CommunityScore → Explainable business score
	•	ContentItem → Reddit post ingestion
	•	Entity → Extracted named entities
	•	Edge → Relationships with confidence + evidence

    Company
 ├── Subreddits
 ├── Content Items
 ├── Entities
 └── Graph Edges (with evidence)


⸻

📦 Tech Stack
	•	Backend: FastAPI, Python 3.11
	•	Database: PostgreSQL 16
	•	ORM: SQLAlchemy
	•	NLP: spaCy + rule-based relation inference
	•	Infra: Docker, Docker Compose

⸻

▶️ How to Run

Prerequisites
	•	Docker
	•	Docker Compose

Start the system
docker compose up --build

Services
	•	Backend API: http://localhost:8000
	•	Swagger Docs: http://localhost:8000/docs
	•	Frontend (optional): http://localhost:3000

⸻

🩺 Health Checks
GET /health
GET /health/db

Expected outcomes: 
{ "status": "ok" }
{ "status": "ok", "db": "connected" }


⸻

🔄 Core API Flow (Demo Path)

1️⃣ Create a company
POST /companies

Example
{
  "name": "OpenAI Demo",
  "domain": "openai.com"
}


⸻

2️⃣ Run discovery
POST /companies/{company_id}/run_discovery

This step:
	•	Discovers subreddits
	•	Scores communities
	•	Ingests content
	•	Extracts entities
	•	Builds relationship edges

Reddit rate limits (429) are handled gracefully with fallbacks.

⸻

3️⃣ View explainable community scores
GET /companies/{company_id}/communities/explain

Example output:
{
  "topic_match": 1.00,
  "mentions": 0.70,
  "engagement": 0.82,
  "audience": 0.39,
  "freshness": 0.50,
  "business_value": 0.75
}

Every score component is transparent and auditable.

⸻

4️⃣ View entity graph
GET /graph/edges

Returns relationships such as:
	•	CEO_OF
	•	PARTNERS_WITH
	•	USES_API
	•	MENTIONED_ON

⸻

5️⃣ View edge evidence
GET /graph/edges/{edge_id}/evidence

Each edge includes:
	•	Confidence score
	•	Textual evidence
	•	Source content

⸻

📸 Screenshots

Screenshots included in /screenshots:
	•	social1.png — Swagger / OpenAPI overview
	•	social2.png — Company creation & discovery endpoints
	•	social3.png — Relationship graph (entities + edges)
	•	social4.png — Demo flow walkthrough

These illustrate the full end-to-end pipeline.

⸻

📊 Example Results (Single Run)
Subreddits:      140+
Content Items:  500+
Entities:       230+
Edges:           10+


⸻

🧪 Design Decisions

Why rule-based relations?
	•	Predictable
	•	Auditable
	•	Easy to extend
	•	Strong foundation before ML

Why explainable scores?
	•	Stakeholder trust
	•	Debuggable outputs
	•	Production readiness

Why Docker?
	•	Reproducibility
	•	Simple onboarding
	•	Deployment parity

⸻

🔮 Future Improvements
	•	Async ingestion (Celery / RQ)
	•	LLM-based relation inference
	•	Graph visualization frontend (D3 / Cytoscape)
	•	Time-decayed scoring
	•	Source weighting (news, Twitter, GitHub)

⸻

🎥 Demo Video

A short Loom walkthrough accompanies this submission, covering:
	•	Architecture overview
	•	Live API demo
	•	Explainability & graph features

⸻

👤 Author

Venkat Praveen Ambati
Full-Stack / Backend Engineer
Focus: Backend Systems, Data Pipelines, Explainable AI

⸻
📌 Future improvements and roadmap are documented in `FUTURE_ENHANCEMENTS.md`.