# Project Overview

## Problem Statement

Modern AI assistants (ChatGPT, Gemini, Claude) require internet access and paid API subscriptions. They send user data to remote servers, raising privacy concerns. Developers and students who want to experiment with AI tools face cost barriers and connectivity requirements.

This project solves three problems:
1. **Cost** — no API fees; runs entirely on the local machine
2. **Privacy** — all data stays on-device
3. **Learning** — provides a full-stack AI application to study and extend

---

## Objectives

1. Build a production-quality local AI assistant using open-source models via Ollama
2. Demonstrate full-stack Python development (FastAPI + Streamlit)
3. Implement conversation memory that persists across sessions
4. Create a modular tool-calling system without arbitrary code execution
5. Integrate a career guidance module (CIA) to support professional development
6. Deliver comprehensive documentation and an automated test suite

---

## Proposed Solution

A three-layer application:

**Layer 1 — AI Engine**  
Ollama runs locally serving Llama 3 and Mistral. The `OllamaClient` communicates with it via HTTP. The `PromptManager` constructs context-aware message lists injecting system prompt, conversation history, and relevant long-term memory.

**Layer 2 — Backend (FastAPI)**  
A REST API exposes all application functionality: chat, model management, memory CRUD, career guidance, tool execution, and settings. SQLite stores conversations, messages, user memory, and settings via SQLAlchemy ORM.

**Layer 3 — Frontend (Streamlit)**  
A single-page application with sidebar navigation. The frontend communicates with the backend over HTTP so both layers can be developed, tested, and deployed independently.

---

## Scope

**In scope:**
- Local Ollama integration with Llama 3 and Mistral
- Full chat interface with message history
- Short-term and long-term memory
- Five built-in tools: calculator, datetime, career guidance, web search, memory retrieval
- CIA career guidance module with mock and live modes
- FastAPI REST API with Swagger documentation
- Streamlit professional frontend
- SQLite database with auto-initialisation
- Windows setup automation
- Automated test suite (no external services required)
- Technical documentation

**Out of scope:**
- Voice interface
- Multi-user authentication
- Cloud deployment
- Real-time streaming in the frontend
- Fine-tuning models

---

## Expected Outcomes

| Outcome | Measurement |
|---|---|
| Working chat interface | User can send messages and receive model responses |
| Persistent memory | Memories survive application restart |
| Tool calling | Calculator, datetime, career tools execute correctly |
| CIA integration | Mock mode returns structured career data; live mode is wired |
| Test coverage | All major components covered by automated tests |
| Documentation | Six documents covering installation, architecture, API, testing, and usage |

---

## Four-Week Development Plan

| Week | Focus |
|---|---|
| Week 1 | Project setup, Ollama installation, model integration, baseline chat |
| Week 2 | Core chat, custom system prompt, conversation memory, SQLite persistence |
| Week 3 | Tool calling, CIA integration, frontend-backend wiring, functional testing |
| Week 4 | Edge cases, bug fixing, documentation, demo preparation, final submission |
