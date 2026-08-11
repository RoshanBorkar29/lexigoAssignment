from fastapi import FastAPI
from app.api.routes import router

app=FastAPI(
    title="LEGIXO DOCUMENT Q&A API", 
)
@app.get("/")
def root():
    return {
        "message": "Legixo Document Q&A API",
        "docs": "/docs",
    }
@app.get("/health")
def health():
    return{
        "status":"ok",
    }
app.include_router(router)