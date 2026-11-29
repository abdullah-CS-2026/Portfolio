import json
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.config import FRONTEND_URL, GROQ_API_KEY
from app.rag import load_knowledge, search_knowledge
from app.chat import generate_response


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary conversation storage
conversations = {}


class ChatRequest(BaseModel):
    message: str
    conversation_id: str


@app.on_event("startup")
def startup():
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing from .env")

    load_knowledge()


@app.get("/api/health")
def health():
    return {"status": "running"}


@app.post("/api/chat/stream")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        return {"error": "Message cannot be empty"}

    if len(message) > 2000:
        return {"error": "Message is too long"}

    conversation_id = request.conversation_id

    if conversation_id not in conversations:
        conversations[conversation_id] = []

    history = conversations[conversation_id]

    def response_stream():

        yield f"data: {json.dumps({'type': 'start'})}\n\n"

        try:
            # Include recent conversation when searching for context
            recent_context = " ".join(
                item["content"] for item in history[-4:]
            )

            search_query = f"{recent_context} {message}"

            relevant_chunks = search_knowledge(search_query)

            context = "\n\n".join(
                chunk["text"] for chunk in relevant_chunks
            )

            sources = list({
                chunk["source"] for chunk in relevant_chunks
            })

            yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"

            stream = generate_response(
                message,
                history,
                context
            )

            answer = ""

            for chunk in stream:
                token = chunk.choices[0].delta.content

                if token:
                    answer += token

                    yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"

            history.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": answer}
            ])

            conversations[conversation_id] = history[-10:]

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as error:
            print("Chat error:", error)

            yield f"data: {json.dumps({'type': 'error', 'message': 'Something went wrong. Please try again.'})}\n\n"

    return StreamingResponse(
        response_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )