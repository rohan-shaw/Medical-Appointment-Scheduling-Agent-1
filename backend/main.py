import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
import os

# Import CORS middleware
from fastapi.middleware.cors import CORSMiddleware

from .api import chat as chat_api

load_dotenv()
app = FastAPI(
    title="Medical Appointment Scheduling Agent",
    description="An intelligent agent to help patients schedule medical appointments.",
    version="1.0.0"
)

# --- Add CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Allow your React app
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

app.include_router(chat_api.router, prefix="/api", tags=["Chat Agent"])

@app.get("/", tags=["Health Check"])
async def health_check():
    return {"status": "ok", "message": "Welcome to the Medical Scheduling Agent API"}

if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)