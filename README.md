# AI LLM Tools

A collection of AI-powered tools using local LLMs and machine learning, optimized for Raspberry Pi. Four tools in one repository:

| Tool | Description |
|------|-------------|
| **Image Generator** | Text-to-image generation using Stable Diffusion v1.5 |
| **Local LLM Server** | Web-based chatbot using Ollama + Phi-3.5 |
| **Email Generator** | Generate professional emails from SOP documents |
| **Doc Analysis Agent** | RAG-based document Q&A chatbot using LlamaIndex |

## Tools Overview

---

### 1. AI Image Generator

Generate images from text prompts using Stable Diffusion v1.5 running on CPU.

**Features:**
- Text-to-image generation with adjustable inference steps (5-50) and guidance scale (1-20)
- Web interface with prompt input and parameter sliders
- Generates 416x416 images optimized for CPU

**Stack:** Flask, Hugging Face Diffusers, PyTorch, Stable Diffusion v1.5

```bash
cd image-generator
pip install flask torch diffusers
python app.py
# Open http://localhost:5000
```

---

### 2. Local LLM Server

A ChatGPT-style chatbot that runs entirely offline using Ollama and Phi-3.5 model.

**Features:**
- Streaming responses with server-sent events
- Dark-themed chat UI with message bubbles and typing indicator
- Systemd service for auto-start on boot
- Optimized for Raspberry Pi deployment

**Stack:** Flask, Ollama, Phi-3.5

```bash
cd local-llm-server
pip install flask requests
ollama pull phi3.5
python chatbot.py
# Open http://localhost:5000
```

**Auto-start on boot (Raspberry Pi):**
```bash
# Create systemd service (see run_boot.txt for details)
sudo nano /etc/systemd/system/chatbot.service
sudo systemctl enable chatbot.service
sudo systemctl start chatbot.service
```

---

### 3. AI Email Generator

Upload an SOP document (PDF, DOCX, TXT) and generate professional business emails with customizable tone.

**Features:**
- Supports PDF, DOCX, and TXT document parsing
- Configurable tone: Professional, Formal, Polite, Assertive
- One-click copy to clipboard
- Purple gradient web UI

**Stack:** Flask, PyPDF2, python-docx, Ollama + Phi-3.5

```bash
cd email-generator
pip install flask PyPDF2 python-docx requests
ollama pull phi3.5
python app.py
# Open http://localhost:5000
```

---

### 4. Doc Analysis Agent

A Retrieval-Augmented Generation (RAG) chatbot that answers questions exclusively from uploaded documents. Uses ReAct agent pattern for reasoning.

**Features:**
- Upload PDF/TXT/MD documents via Streamlit UI
- Indexes documents using LlamaIndex with Ollama embeddings
- ReAct agent that only answers from document context
- Streaming responses with typing effect
- Singleton agent with cached initialization

**Stack:** Streamlit, LlamaIndex, OpenRouter LLM, Ollama Embeddings (all-minilm:22m)

```bash
cd doc-analysis-agent
pip install llama-index-core llama-index-llms-ollama llama-index-embeddings-ollama llama-index-llms-openrouter nest-asyncio python-dotenv streamlit

# Set OpenRouter API key
export OPEN_ROUTER_KEY="your_key_here"

streamlit run doc_agent_app.py
```

---

## Project Structure

```
ai-llm-tools/
├── image-generator/
│   ├── app.py                  # Flask web server
│   ├── main.py                 # Stable Diffusion core logic
│   └── templates/index.html    # Web UI
├── local-llm-server/
│   ├── chatbot.py              # Flask + Ollama chat server
│   ├── basic_app1.py           # Minimal test
│   ├── basic_app2.py           # Streaming test
│   ├── templates/index.html    # Chat UI
│   └── run_boot.txt            # Systemd setup guide
├── email-generator/
│   ├── app.py                  # Flask web server
│   └── templates/index.html    # Email generation UI
├── doc-analysis-agent/
│   ├── doc_agent_app.py        # Streamlit app
│   ├── doc_agent.py            # Core RAG agent
│   ├── installations.txt       # Dependency guide
│   └── docs/                   # Sample documents
│       ├── EcoCharge.pdf
│       ├── EduSpark.pdf
│       └── HealthMate.pdf
└── README.md
```

## Common Requirements

All tools require Python 3.8+ and Ollama (for LLM-based tools). Install Ollama:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

## License

MIT
