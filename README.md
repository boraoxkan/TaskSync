# TaskSync

AI-powered task matching and tracking system that automatically links GitHub commits to project tasks.

## Overview

TaskSync monitors GitHub push events, analyzes code changes using Google Gemini AI, and automatically updates the status of matching tasks in your project management system. This eliminates the manual effort of updating task statuses when committing code.

## How It Works

```
GitHub Push → Webhook → Code Analysis (Gemini AI) → Task Matching → Status Update
```

1. **GitHub Event**: Developer pushes code to the repository
2. **Webhook Processing**: TaskSync receives the push event via webhook
3. **User Lookup**: Identifies the developer from their GitHub username
4. **Task Retrieval**: Fetches the developer's active tasks
5. **AI Analysis**: Gemini AI analyzes the code diff and matches it to a task
6. **Decision**: If confidence score ≥ 0.85, the task status is updated to "In Review"

## Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.13 | Core language |
| Flask | Web framework for webhook endpoints |
| Google Gemini AI | LLM for code analysis and task matching |
| GitHub Webhooks | Receiving push events |

## Project Structure

```
TaskSync/
├── agent_app.py        # Main Flask app with Gemini integration
├── mock_main_app.py    # Mock data layer (user & task operations)
├── mock_data.json      # Sample data (users and tasks)
├── check_models.py     # Utility to list available Gemini models
├── requirements.txt    # Python dependencies
└── .env                # Environment variables (API keys)
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/TaskSync.git
   cd TaskSync
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

5. **Run the application**
   ```bash
   python agent_app.py
   ```

   The server will start at `http://localhost:5001`

## API Endpoints

### POST /github-webhook

Receives GitHub push events and processes them.

**Request**: GitHub webhook payload

**Response**:
```json
{
  "status": "OK",
  "action": "Task GT-101 moved to In Review"
}
```

Or if confidence is low:
```json
{
  "status": "NO_ACTION",
  "reason": "Low confidence score"
}
```

## Configuration

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Google Gemini API key |
| `CONFIDENCE_THRESHOLD` | Minimum confidence score for auto-update (default: 0.85) |

## Example Scenario

1. Developer **Ali Veli** (`aliveli-dev`) pushes JWT authentication code
2. TaskSync receives the webhook
3. Gemini analyzes the code and finds it matches task **GT-101**: "Set up user authentication infrastructure"
4. Confidence score: **0.92** (above threshold)
5. Task GT-101 status automatically changes from "To Do" to "In Review"

## Current Status

This is an MVP (Minimum Viable Product) with mock data. Future development includes:
- Real database integration
- Full GitHub API integration for fetching diffs
- Integration with task management platforms (Jira, Trello, etc.)
- Support for multiple repositories

## License

MIT License
