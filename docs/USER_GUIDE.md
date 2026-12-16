# User Guide

## Starting the Application

1. **Start Ollama** (if not auto-started): open a terminal and run `ollama serve`
2. **Run** `start_backend.bat` — keep this window open
3. **Run** `start_frontend.bat` — your browser opens at http://localhost:8501

---

## Interface Overview

The application has a **sidebar** on the left and a **main panel** on the right.

**Sidebar controls:**
- Ollama connection status (green = online, red = offline)
- Model selector dropdown
- Temperature slider
- Tool and memory toggles
- Navigation (Chat / Memory / Career Guidance / Settings)

---

## Using the Chat

1. Navigate to **💬 Chat** (default page)
2. Type your message in the text area at the bottom
3. Click **Send** or press Enter
4. The AI response appears in the chat area above

**Clear the chat:** Click the **🗑️ Clear Chat** button to start a fresh conversation.

**Examples to try:**
- `What is FastAPI and when should I use it?`
- `Explain machine learning in simple terms`
- `Help me debug this Python code: [paste code]`
- `What is 15% of 2500?`
- `What day is today?`
- `Give me career advice for becoming an AI engineer`

---

## Switching Models

In the sidebar, use the **Select Model** dropdown.

- Options shown are models actually installed in Ollama
- If the list is empty, Ollama is offline or no models are installed
- Run `ollama pull llama3` or `ollama pull mistral` to install models

**Model characteristics:**
- **Llama 3** — Meta's model, good general-purpose assistant
- **Mistral** — Efficient, fast, strong on coding tasks

---

## Using the Custom System Prompt

1. In the Chat page, click the **⚙️ Custom System Prompt** expander
2. Type your custom persona or instructions
3. Click **Save System Prompt**

The prompt is active for the current browser session. To make it permanent, go to **Settings** and save it there.

**Example custom prompts:**
```
You are a Python expert. Always provide code examples. 
Prefer concise, well-commented code.
```
```
You are a career counsellor for software engineers.
Focus on practical, actionable advice.
```

---

## Managing Memory

Navigate to **🧠 Memory** in the sidebar.

### Viewing saved memories
- All entries are shown with their category, key, and value
- Use the **Filter by Category** dropdown to narrow results
- Click an entry to expand and see the full value

### Saving a memory
1. Click the **➕ Save New Memory** tab
2. Enter a **Key** (what it is, e.g. "preferred_language")
3. Enter the **Value** (the information, e.g. "Python")
4. Select a **Category**
5. Add optional **Tags**
6. Click **Save Memory**

Once saved, the AI will automatically inject relevant memories into the context when you chat.

**Example memories to save:**
- Key: `career_goal`, Value: `Become an ML Engineer by 2026`, Category: `career`
- Key: `tech_stack`, Value: `Python, FastAPI, React, PostgreSQL`, Category: `skill`
- Key: `current_project`, Value: `Building a local AI assistant for internship`, Category: `project`

### Deleting a memory
Expand the memory entry and click the **🗑️ Delete** button.

---

## Career Guidance

Navigate to **🎯 Career Guidance** in the sidebar.

> Note: Career data runs in **Demo Mode** by default (clearly labelled). It provides realistic simulated data. To connect a real CIA service, see `.env` configuration.

### Career Paths tab
Click **Load Career Paths** to see recommended career paths with salary data, demand levels, and required skills.

### Skill Gap tab
1. Enter your current skills (comma-separated)
2. Select your target role
3. Click **Analyse Skill Gap**
4. Review the identified gaps and recommended learning steps

### Internships tab
Browse available internship opportunities. Use the role filter to narrow results.

### Resume Review tab
1. Paste your resume text
2. Select your target role
3. Click **Analyse Resume**
4. Get a score and specific improvement suggestions

---

## Application Settings

Navigate to **⚙️ Settings** in the sidebar.

- **System Prompt** — the persistent default assistant persona
- **Default Model** — which model is used when none is specified
- **Max History Messages** — how many past messages are included in AI context
- **Temperature** — creativity level (0 = precise, 1.5 = very creative)

Changes are saved to the database and persist after restart.

The **Available Tools** tab shows all tools the AI can use automatically.

---

## How Tool Calling Works

The AI automatically detects when a tool would help:

| You say | Tool activated |
|---|---|
| "Calculate 15% of 3200" | Calculator |
| "What time is it?" | DateTime |
| "Give me a career roadmap" | Career Guidance |
| "What do you remember about my project?" | Memory Retrieval |

When a tool runs, a **🔧 Tool: tool_name** badge appears on the assistant message.

---

## Tips for Best Results

1. **Be specific** — "Explain Python decorators with an example" gets better results than "Tell me about Python"
2. **Use memory** — save your skills and goals, the AI will reference them automatically
3. **Lower temperature** for factual questions (0.2–0.4), higher for creative tasks (0.7–1.0)
4. **Clear chat** when switching topics — a fresh context prevents confusion
5. **Try both models** — Mistral is often faster, Llama 3 gives longer detailed responses
