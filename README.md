# Perla



## Architecture Summary for CS-AI Portfolio



### Overview

A local AI prompt-automation and QA pipeline for generating structured prompts for Stable Diffusion / ComfyUI image generation, with built-in quality assurance gates.



### Components



```

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐

│   Prompt Builder │────▶│    QA Gate      │────▶│  ComfyUI Client │

│                 │     │                 │     │                 │

│ • Subject       │     │ • Symmetry      │     │ • Queue Submit  │

│ • Positive      │     │ • Forbidden     │     │ • Dry-Run Mode  │

│ • Negative      │     │ • Retry Logic   │     │ • Fallback      │

└─────────────────┘     └─────────────────┘     └─────────────────┘

```



### Key Features



1. **Prompt Builder** (`src/prompt_builder.py`)

   - Calls local LLM API (`http://127.0.0.1:1234/v1/chat/completions`)

   - Fallback to mock mode when API unreachable

   - Maintains eye/anatomy constraints in negative prompts

   - Controls pose variation



2. **QA Gate** (`src/qa_gate.py`)

   - Validates image metadata/metrics

   - Symmetry minimum threshold enforcement

   - Forbidden token detection (anatomy/watermarks)

   - Returns retry payload with same `job_id` on rejection



3. **ComfyUI Client** (`src/comfy_client.py`)

   - Optional `/prompt` queue submitter

   - Dry-run support for testing

   - Graceful fallback to dry-run mode



4. **JSON Schema** (`schemas/job.schema.json`)

   - Strict validation with `job_id`, `subject`, `prompts`, `camera_lock`, `qa_checks`



### Installation & Usage



```bash

# Install dependencies

pip install requests jsonschema pytest



# Run tests

pytest tests/



# Generate prompt for a subject

python src/prompt_builder.py --subject "portrait" --job-id "JOB001"

```



### Portfolio Relevance



This project demonstrates:

- **AI System Design**: Modular architecture with clear separation of concerns

- **Quality Assurance**: Automated validation gates and retry mechanisms

- **API Integration**: Local LLM integration with fallback strategies

- **Testing**: Comprehensive test coverage for all components

- **Documentation**: Clear technical documentation and code organization



## Notes for Local Models (LM Studio)

- Thinking/reasoning models (e.g., Qwen3.6-40B) may take longer than default HTTP timeouts. Use a higher timeout (e.g., `300s`) when calling the local endpoint.

- If the model wraps output in markdown code fences (```` ```json ````), strip the fences before parsing JSON.

- Install dependencies before running: `pip install -r requirements.txt`



---

*Built by Carean*
