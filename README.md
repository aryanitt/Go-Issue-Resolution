# Go Issue Resolution Framework

A modular, pipeline-driven code automation framework designed to analyze, modify, test, and resolve issues in open-source Go repositories. 

The system implements a collaborative pipeline of specialized modules featuring a state-machine orchestrator, a robust command-line terminal interface, and an interactive, real-time web dashboard.

---

## 🚀 Key Features

* **Modular Pipeline Architecture**: Implements a dedicated flow using:
  * **Planner Module**: Assesses the issue and creates an implementation plan.
  * **Explorer Module**: Searches symbols, inspects files, and traces code patterns.
  * **Coder Module**: Makes targeted code edits and applies patch diffs.
  * **Tester Module**: Identifies tests, writes new unit checks, and verifies execution.
  * **Reviewer Module**: Checks modifications for Go idioms, code styles, and safety.
  * **PR Gen Module**: Automatically drafts the pull request title and body.
* **Extensible Engine Backends**: Supports **OpenAI (GPT-4o)**, **Anthropic (Claude 3.5)**, **Google Gemini (Gemini 2.5)**, and a **Mock Simulation mode** (allows local runs without API keys or costs).
* **Interactive Web Dashboard**: Beautiful web interface (FastAPI + glassmorphic dark CSS) showing real-time workflow logic traces, active stage graphs, file diff overlays, and test output streams.
* **Resilient Tooling**: Built-in AST helpers, text search, git controllers, and testing modules with automatic environment fallback handling.

---

## 🛠️ Architecture Overview

```mermaid
graph TD
    User([GitHub Issue]) --> Orchestrator
    Orchestrator --> Planner[Planner Module]
    Planner --> Explorer[Explorer Module]
    Explorer --> Coder[Coder Module]
    Coder --> Tester[Tester Module]
    Tester --> Reviewer[Reviewer Module]
    Reviewer -- "Approved" --> PR[PR Gen Module]
    Reviewer -- "Changes Required" --> Coder
    PR --> Done([PR Draft & Code Patch])

    subgraph Tools [Unified Toolsets]
        direction LR
        t1(Code Search)
        t2(File Reader)
        t3(Git Controller)
        t4(Go Test Executor)
    end

    Explorer & Coder & Tester & Reviewer -.-> Tools
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3.8+** installed. You do not need Go installed locally to evaluate; the validation tools will gracefully fall back to simulation outputs if the `go` command is not in your system PATH.

### 2. Install Dependencies
Clone the repository and install requirements:
```bash
pip install -r requirements.txt
```

### 3. Initialize Target Repositories (Sandbox)
Run the setup script to automatically clone sandboxed copies of `gin-gonic/gin` and `spf13/cobra` for the agents to explore:
```bash
python setup_demo.py
```

---

## 🖥️ How to Run

You can run the issue solver in either terminal CLI mode or via the local web dashboard.

### Option A: The Web Dashboard (Recommended)

1. Launch the FastAPI server:
   ```bash
   python -m uvicorn web.server:app --port 8000
   ```
2. Open your web browser and navigate to: **`http://localhost:8000`**
3. Select **"Mock / Simulation Mode"** (or choose a real LLM provider and API key).
4. Fill in the parameters using one of the copy-pasteable examples below and click **"Launch Solver Agent Workflow"**.

#### Example 1: `gin-gonic/gin` (Issue Case A)
* **Local Repository Path**: `./demo_repos/gin`
* **GitHub Issue Title**: `Enforce custom writer in RecoveryWithWriter`
* **GitHub Issue Description**: `The gin-gonic/gin recovery middleware doesn't respect custom io.Writer values passed to RecoveryWithWriter when no custom recovery handler function is explicitly provided, falling back to gin.DefaultWriter.`

#### Example 2: `gin-gonic/gin` (Issue Case B)
* **Local Repository Path**: `./demo_repos/gin`
* **GitHub Issue Title**: `Allow request-level MaxMultipartMemory config`
* **GitHub Issue Description**: `Currently, MaxMultipartMemory is configured globally on the Engine instance. There is no way to override the max multipart memory buffer size on a per-request basis inside a custom route handler.`

#### Example 3: `spf13/cobra` (Issue Case A)
* **Local Repository Path**: `./demo_repos/cobra`
* **GitHub Issue Title**: `Allow command flag errors to be format-customizable`
* **GitHub Issue Description**: `Cobra command flag parsing doesn't let users customize the style and format of errors returned during Flag parsing. We need to add a SetFlagErrorFunc callback to customize this error formatting.`

#### Example 4: `spf13/cobra` (Issue Case B)
* **Local Repository Path**: `./demo_repos/cobra`
* **GitHub Issue Title**: `Add SetHelpTemplate method on Command`
* **GitHub Issue Description**: `Cobra does not offer a direct method SetHelpTemplate on Command instances to easily customize the help message output text. Callers want to set help templates per subcommand rather than inheriting parent values.`

---

### Option B: The Command-Line Interface

Run the solver on your terminal using the sandboxed repositories.

#### For `gin-gonic/gin`:
```bash
python cli.py --repo-path ./demo_repos/gin --issue-title "Enforce custom writer in RecoveryWithWriter" --issue-desc "The gin-gonic/gin recovery middleware doesn't respect custom io.Writer values passed to RecoveryWithWriter when no custom recovery handler function is explicitly provided, falling back to gin.DefaultWriter." --provider mock
```

#### For `spf13/cobra`:
```bash
python cli.py --repo-path ./demo_repos/cobra --issue-title "Allow command flag errors to be format-customizable" --issue-desc "Cobra command flag parsing doesn't let users customize the style and format of errors returned during Flag parsing. We need to add a SetFlagErrorFunc callback to customize this error formatting." --provider mock
```

*For real executions using OpenAI, Anthropic, or Gemini, change `--provider` to the respective provider name and set your environment variables (e.g. `set GEMINI_API_KEY=your_key` or `export OPENAI_API_KEY=your_key` before running).*

---

## 📁 Repository Structure

```
├── core/
│   ├── agent.py          # Base module and tag parsing loops
│   ├── llm.py            # Unified backend provider class (OpenAI, Anthropic, Gemini, Mock)
│   └── orchestrator.py   # State machine orchestrator running sequential phases
├── agents/
│   ├── planner.py        # Implementation Planner Module
│   ├── explorer.py       # Code search Explorer Module
│   ├── coder.py          # File modifier Coder Module
│   ├── tester.py         # Test writer & runner Tester Module
│   ├── reviewer.py       # Diff validation Reviewer Module
│   └── pr_generator.py   # Pull Request Summary Module
├── tools/
│   ├── base.py           # Tool base interfaces & schemas
│   ├── repo_tools.py     # File reader, recursive list, and search regex
│   ├── git_tools.py      # Git checkout branch and diff format patches
│   └── val_tools.py      # Subprocess Go test, compile, and linter modules
├── web/
│   ├── server.py         # FastAPI backend (endpoints & SSE streams)
│   └── static/           # UI elements (HTML, dark glassmorphism styling, client JS)
├── setup_demo.py         # Automated git sandbox cloner
├── cli.py                # Console executor running rich layout
└── requirements.txt      # Python dependencies
```

---

## 🎨 Extensibility Guide

### Adding a New Tool
To add a new tool, inherit from `BaseTool` in `tools/base.py` and register it in `core/orchestrator.py`:
```python
from tools.base import BaseTool

class FormatCodeTool(BaseTool):
    name = "format_code"
    description = "Formats Go file using gofmt. Args: file_path (str)"

    def execute(self, file_path: str) -> str:
        # tool implementation
        return "success"
```

### Supporting a New Backend Client
To support a new backend provider, update `core/llm.py`'s `generate` method to call your provider's custom processing engine.

---

## 📷 Screenshots

Here is a visual walkthrough of the local web dashboard in action:

### 1. Configuration Interface
![Configuration Interface](assets/dashboard_setup.png)

### 2. Live Process Execution and Code Diff
![Live Execution and Diff](assets/dashboard_workflow.png)

### 3. Verification Test logs
![Verification Test Logs](assets/dashboard_test_summary.png)
