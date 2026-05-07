# Draft Agents — Building AI Agents from Scratch

Four iterative versions of a tool-calling AI agent, each one building on top of the last. I wrote these to learn how agents actually work under the hood before reaching for frameworks — starting from raw HTTP requests to a local LLM and ending with RAG-powered retrieval using vector stores.

This was the foundation for everything else in my agent engineering journey.

---

## What's Inside

### `agent_v1.py` — Raw HTTP + Manual Tool Dispatch

The starting point. No frameworks, no LangChain, nothing — just Python's `requests` library sending POST to a local LLM running on [LM Studio](https://lmstudio.ai/).

I wrote the entire system prompt by hand to force the model into returning structured JSON with `response`, `tool`, and `args` fields. The agent manages a task list and a key-value memory store. Tool dispatch is a simple dictionary lookup — if the model says `"tool": "add"`, we call `self.add(args)`.

**Key decisions:**
- Used `llama-3.2-3b-instruct` locally via LM Studio
- Manual JSON parsing from model output with fallback handling
- Conversation history maintained in a list of dicts
- Tool registry as a plain Python dict mapping names to methods

```
User → raw HTTP POST → LLM → JSON parse → tool dispatch → loop
```

This version breaks a lot (the model doesn't always return valid JSON), but that was the point — I wanted to see exactly where things fail before adding abstractions.

---

### `agent_v2.py` — Migrating to LangChain

Same agent concept, but I replaced the plumbing:
- `requests.post()` → `ChatOpenAI` from `langchain_openai`
- String dicts → `HumanMessage`, `AIMessage`, `SystemMessage`
- Manual JSON body → LangChain handles the API payload

The model is still the same `llama-3.2-3b-instruct`, but now served over local network (`192.168.1.17:1234/v1`) — I was running LM Studio on a different machine at that point.

The jump in code clarity was real. Message history went from manual list management to proper typed objects. The system prompt is the same hand-written one from v1, and the output is still parsed with `json.loads()` + try/except.

---

### `agent_v3.py` — Structured Output with Pydantic

This version changed everything. Instead of hoping the LLM returns valid JSON and parsing it myself, I used LangChain's `with_structured_output()` with a Pydantic model:

```python
class AgentResponse(BaseModel):
    response: str
    tool: str
    args: List[str]
```

The model is now **forced** to return data matching this schema. No more `json.loads()`, no more try/except parsing — just a clean Pydantic object back from the LLM.

I also moved from local inference to [Groq](https://groq.com/) cloud API (`openai/gpt-oss-20b`) for faster iteration. And the tool functions got nested inside the agent class with proper docstrings.

**What clicked:** Structured output is the single most important pattern for building reliable agents. The jump from "parse and pray" to "guaranteed schema" is massive.

---

### `agent_v4.py` — Adding RAG (Retrieval-Augmented Generation)

Final evolution. I added a knowledge base so the agent doesn't just rely on what the LLM already knows:

- **Document loading**: `TextLoader` reads `DiSports.txt` (a health & fitness knowledge base)
- **Chunking**: `RecursiveCharacterTextSplitter` with 200-char chunks and 20-char overlap
- **Embeddings**: Cohere `embed-english-v3.0` for vectorizing the chunks
- **Vector store**: FAISS for similarity search at query time

When the user asks a question, the agent runs `vector_store.similarity_search(prompt, k=3)` to grab the 3 most relevant chunks, injects them into the system prompt as context, and the LLM answers grounded in that data.

```
User query → FAISS similarity search → top 3 chunks → inject into prompt → LLM → response
```

The agent is now a sports and health coach that answers based on real training data — not hallucinations.

---

## The Progression

```
v1: Manual HTTP → manual JSON → manual dispatch     (understand the machine)
v2: LangChain abstraction → typed messages           (cleaner code, same logic)
v3: Pydantic structured output → guaranteed schema   (reliability jump)
v4: FAISS + Cohere → RAG retrieval → grounded answers(knowledge-augmented)
```

Each version solves a real problem I hit in the previous one:
- v1 → v2: "I'm writing too much boilerplate for API calls"
- v2 → v3: "The model keeps returning broken JSON"
- v3 → v4: "The model doesn't know domain-specific things"

---

## Project Structure

```
draft_agents/
├── agent_v1.py          # Raw HTTP to local LLM
├── agent_v2.py          # LangChain migration
├── agent_v3.py          # Pydantic structured output
├── agent_v4.py          # RAG with FAISS + Cohere
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Setup

```bash
# Clone and enter the folder
cd draft_agents

# Create a virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy env template and fill in your keys
cp .env.example .env
```

### For v1 and v2:
You need [LM Studio](https://lmstudio.ai/) running locally with `llama-3.2-3b-instruct` loaded and the API server started.

### For v3 and v4:
You need a [Groq API key](https://console.groq.com/) and a [Cohere API key](https://dashboard.cohere.com/) (v4 only, for embeddings).

### Running

```bash
# Run any version
python agent_v1.py
python agent_v2.py
python agent_v3.py
python agent_v4.py
```

Each version starts a CLI chat loop. Type your messages, the agent responds. Type `exit` to quit.

---

## Environment Variables

| Variable | Used In | Description |
|----------|---------|-------------|
| `api_key` | v3, v4 | Groq API key for cloud LLM inference |
| `COHERE_API_KEY` | v4 | Cohere API key for embedding model |
| `LMSTUDIO_BASE_URL` | v1, v2 | Local LM Studio server URL (default: `http://localhost:1234/v1`) |

---

## Tech Stack

- **LLMs**: Llama 3.2 3B (local via LM Studio), GPT-OSS 20B (Groq cloud)
- **Frameworks**: LangChain, Pydantic
- **Embeddings**: Cohere embed-english-v3.0
- **Vector Store**: FAISS
- **Python**: requests, python-dotenv

---

## What I Learned

Building v1 from absolute scratch — writing the HTTP call, parsing the JSON, dispatching tools manually — taught me more about how agents work than any tutorial or course. When you strip away LangChain and see the raw request/response cycle, you understand what every abstraction layer is doing and why it exists.

By the time I got to v4, I had a solid mental model of: model inference → structured output → tool routing → retrieval augmentation. That foundation made the LangGraph agents I built next (interviewer, sports, travel, OCR) come together much faster.
