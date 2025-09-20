# BookmarkAgent AI Worker

Python worker that processes bookmarks with AI.

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Install Playwright: `playwright install chromium`
3. Set environment variables in `.env`
4. Run: `python -m app.main`

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key
- `CHECK_INTERVAL`: Seconds between checks for new bookmarks