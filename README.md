# MarketMind AI 🚀

MarketMind AI is a professional AI-powered startup and marketing analysis assistant. It helps entrepreneurs transform their ideas into actionable strategies using advanced AI models.

## Features
- **Market Analysis**: Deep dive into demand, trends, and opportunities.
- **Competitor Insights**: Analyze market gaps and competitor weaknesses.
- **Customer Psychology**: Understand buying behavior and emotional triggers.
- **Risk Analysis**: Identify potential hurdles and failure points.
- **Branding Suggestions**: Get brand names, taglines, and identity concepts.
- **AI Image Generation**: Generate a brand concept image using Stability AI.
- **History Tracking**: Keep track of all your startup ideas and their analyses.

## Tech Stack
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Backend**: Python FastAPI
- **Database**: SQLite
- **AI APIs**: 
  - Groq (LLM: llama-3.3-70b-versatile)
  - Tavily (Web Search)
  - Stability AI (Image Generation)

## Setup Instructions

### Prerequisites
- Python 3.8+
- API Keys for Groq, Tavily, and Stability AI (Already configured in `.env`)

### 1. Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the FastAPI server:
   ```bash
   python main.py
   ```
   The server will start at `http://localhost:8000`.

### 2. Frontend Setup
Simply open `frontend/index.html` in your web browser.

## Project Structure
```
marketmind-ai/
│
├── backend/
│   ├── main.py          # FastAPI routes & Orchestrator
│   ├── database.py      # SQLite history management
│   ├── agents.py        # AI Agent functions
│   ├── services.py      # API integrations (Groq, Tavily, Stability)
│   ├── history.db       # SQLite database file
│   └── requirements.txt  # Python dependencies
│
├── frontend/
│   ├── index.html       # UI Layout
│   ├── style.css        # Modern UI Styling
│   ├── script.js        # Frontend logic & API calls
│   └── generated/       # Folder for AI generated images
│
└── README.md            # Project documentation
```

## Usage
1. Enter your startup idea in the input box.
2. Click **Analyze Idea**.
3. Review the AI-generated reports across different cards.
4. Click **Generate Brand Concept Image** to visualize your brand.
5. Access previous analyses from the sidebar.
