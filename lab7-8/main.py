from fastapi import FastAPI
from routers import telemetry, polls

app = FastAPI(
    title="Lab7_8 API (FastAPI)",
    version="v1"
)

app.include_router(telemetry.router)
app.include_router(polls.router)

# Запуск приложения
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)