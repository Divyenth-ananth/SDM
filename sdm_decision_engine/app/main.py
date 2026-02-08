from fastapi import FastAPI
from .api import evaluate as evaluate_router

app = FastAPI(title="SDM Decision Engine (MVP)")
app.include_router(evaluate_router.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, log_level="info")
