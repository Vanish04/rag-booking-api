# Setup

### Requirements

- Python 3.11+
- Docker and Docker Compose
- Groq API key

### 1. Clone the project

```bash
git clone <repository-url>
cd <project-folder>
```

### 2. Start Qdrant and Redis

```bash
docker compose up -d
```

### 3. Set up Python

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Add environment variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Add your Groq API key to the `.env` file:

```env
LLM_API_KEY=your_groq_api_key
```

The other settings have default values in the application. You can change them in `.env` if needed. Do not commit your `.env` file.

### 5. Run the API

```bash
uvicorn app.main:app --reload
```

Once it starts, open:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Run tests

```bash
pytest -q
```
