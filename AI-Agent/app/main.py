
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import RESUME_PATH
from app.services.resume_extractor import extract_resume_text
from app.services.resume_parser import resume_parser
from app.services.chat_service import ask_question_stream
from app.schemas.chat_schema import ChatRequest

# ==========================================
# 1. APPLICATION STARTUP
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("\nLoading resume...")

    resume_text = extract_resume_text(RESUME_PATH)

    resume_data = resume_parser(resume_text)

    app.state.resume_data = resume_data

    print("\nResume loaded successfully.")

    yield

    print("\nAI Agent shutting down.")


app = FastAPI(
    title="Portfolio AI Agent",
    description="AI-powered portfolio assistant",
    version="1.0.0",
    lifespan=lifespan
)


# ==========================================
# 2. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://portfolio-abdullah-dev.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 3. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Portfolio AI Agent is running!"
    }


# ==========================================
# 4. HEALTH ENDPOINT
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# 5. STREAMING CHAT ENDPOINT
# ==========================================

@app.post("/api/chat/stream")
def chat_stream(
    request: ChatRequest,
    http_request: Request
):

    resume_data = http_request.app.state.resume_data

    def generate_response():

        try:

            # Generate answer using Groq

            for token in ask_question_stream(
                request.message,
                resume_data
            ):

                yield (
                    "data: "
                    + json.dumps({
                        "type": "token",
                        "content": token
                    })
                    + "\n\n"
                )

            # Send sources after answer generation

            yield (
                "data: "
                + json.dumps({
                    "type": "sources",
                    "sources": [
                        RESUME_PATH.name
                    ]
                })
                + "\n\n"
            )

        except Exception as error:

            print(f"Chat Error: {error}")

            yield (
                "data: "
                + json.dumps({
                    "type": "error",
                    "message": "Something went wrong while generating the response."
                })
                + "\n\n"
            )

    return StreamingResponse(
        generate_response(),

        media_type="text/event-stream",

        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )