# ATLAS: Autonomous Tool-Linked Agent System

ATLAS is a Level 3 autonomous agent designed to function as a comprehensive personal researcher and operational assistant. It employs a hybrid cognitive architecture combining GraphRAG (Graph-based Retrieval Augmented Generation) for long-term memory with a reactive tool-use system for real-time engagement.

The system operates using a decoupled architecture with a FastAPI backend for state management and tool orchestration, and a Streamlit-based frontend for user interaction.

## Key Features

### Hybrid Memory System (GraphRAG)
ATLAS utilizes a dual-memory approach to maintain context over long time horizons:
- **Vector Memory (Qdrant)**: Handles semantic similarity search for unstructured text retrieval.
- **Graph Memory (Neo4j)**: Models structured relationships between entities (People, Projects, Concepts), allowing the agent to traverse complex data connections.

### Autonomous Tool Use
The agent can autonomously plan and execute multi-step workflows using a variety of tools:
- **Calendar Integration**: Full read/write access to Google Calendar for schedule management (OAuth2 verified).
- **Local System Access**: controlled shell execution for file system navigation and code analysis.
- **Background Automation**: Includes file watchers and cron-based schedulers for proactive assistance.

### Cognitive Architecture
- **LangGraph Orchestration**: Uses a state-machine approach to manage conversation flow, planning, and error recovery.
- **Hybrid Routing**: Dynamically switches between lightweight models (Gemini Flash) for routing and capable models (GPT-4o/Gemini Pro) for reasoning.
- **Self-Correction**: Implements reflection loops to identify execution errors and adjust plans dynamically.

## Technology Stack

- **Language**: Python 3.10+
- **Orchestration**: LangChain, LangGraph
- **Memory**: Neo4j (Graph), Qdrant (Vector)
- **API**: FastAPI, Uvicorn
- **Frontend**: Streamlit
- **Infrastructure**: Docker, Docker Compose

## Installation

### Prerequisites
- Docker and Docker Compose
- Python 3.10 or higher
- Google Cloud Project with Calendar API enabled (for calendar features)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/atlas.git
   cd atlas
   ```

2. **Start Infrastructure**
   Deploy the local database containers for memory persistence:
   ```bash
   docker-compose up -d
   ```

3. **Configure Environment**
   Create a `.env` file in the project root:
   ```bash
   GOOGLE_API_KEY=your_gemini_key
   OPENAI_API_KEY=your_openai_key
   ```
   *Note: If OpenAI keys are omitted, the system falls back to Google Gemini models.*

4. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Google Calendar Setup**
   - Download your OAuth 2.0 `credentials.json` from Google Cloud Console.
   - Place it in the project root directory.

## Usage

ATLAS runs as a distributed system. You must start the backend API first, followed by the frontend interface.

### 1. Start the Backend
The backend handles the agent brain, background workers, and API endpoints.
```bash
python main.py
```
*Server runs on http://localhost:8000*

### 2. Start the Interface
Launch the interactive web UI.
```bash
streamlit run src/interface/app.py
```
*Access the UI at http://localhost:8501*

## Project Structure

- `src/agent`: Core logic, prompt engineering, and graph definitions.
- `src/tools`: Tool implementations (Calendar, Shell, Memory).
- `src/memory`: Connectors for Neo4j and Qdrant.
- `src/interface`: FastAPI routes and Streamlit app.
- `src/automation`: Background schedulers and file watchers.
- `src/utils`: Configuration and helper utilities.

## License

This project is licensed under the MIT License.
