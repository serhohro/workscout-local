import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from council_agent import run_council  # Імпорт твоєї функції

app = FastAPI()

# Дозволяємо HTML-сторінці звертатися до сервера
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Для локальної розробки
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

@app.post("/api/ask")
async def ask_council_endpoint(request: QueryRequest):
    try:
        # Викликаємо твою функцію
        answer = run_council(request.query, is_job=False)
        return {"answer": answer}
    except Exception as e:
        return {"answer": f"Помилка сервера: {str(e)}"}

if __name__ == "__main__":
    print("🚀 Сервер запущено на http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)