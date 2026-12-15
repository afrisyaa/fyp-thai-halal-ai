# HalalInsight AI service

This FastAPI service exposes the Python OCR, translation, Halal classification,
category, and market-analysis code to the Laravel application.

## Start

```powershell
cd C:\xampp\htdocs\firstTry\ai-service
copy .env.example .env
py -m pip install -r requirements.txt
ollama pull phi3
py -m uvicorn app:app --host 127.0.0.1 --port 8001
```

Set `TYPHOON_OCR_API_KEY` in `.env` to a valid rotated API key.
Keep the key private and do not commit `.env`.

Laravel uses `AI_SERVICE_URL=http://127.0.0.1:8001` from `.env`.

Start the Laravel queue worker separately:

```powershell
cd C:\xampp\htdocs\firstTry
php artisan config:clear
php artisan queue:work
```

## Layout (put this folder's contents in your project root, next to your existing files)
```
config.py  main.py  requirements.txt  .env.example
ocr_test.py            <- PATCHED copy of yours (API key from env, safer text cleaning)
market_analysis1.py    <- PATCHED copy of yours (accepts category=, validates, returns floats)
workflow/  status.py routing.py state.py nodes.py recommendation.py adapters.py graph.py api.py
database/repository.py <- new; your old database/db_connection.py is untouched
migrations/001_workflow_support.sql
tests/
```
Unchanged and still used: halal_svm.py, category_svm.py, google_trend.py, sentiment_analysis.py,
market_scoring.py, customer_preference.py. agentic_llm.py is replaced by workflow/ + main.py (keep it as a backup).

## Setup (PowerShell, in your project folder)
1. **Rotate your Typhoon API key** (it was in source files you shared), then:
   `copy .env.example .env` and fill in the new key + MySQL password.
2. `pip install -r requirements.txt`
3. Back up, then run the migration once:
   `mysqldump -u root -p halalinsight_db > backup.sql`
   `mysql -u root -p < migrations/001_workflow_support.sql`
4. Start Ollama with the model: `ollama pull phi3`

## Run
```
python main.py submit --distributor-id 1 --name "Thai chips" --image "C:\path\label.jpg"
python main.py pending
python main.py review --product-id 5
python main.py decide --product-id 5 --staff-id 2 --decision approved --remarks "checked"
```
(`distributor-id 1` and `staff-id 2` match the dummy users in your SQL file.)

## Tests
`python -m unittest discover -s tests -t . -v`  (or `pytest`). tests/test_graph.py needs langgraph installed.
