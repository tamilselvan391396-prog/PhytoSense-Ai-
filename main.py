import base64
import os
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "SET_YOUR_NVIDIA_MODEL_ID")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "https://tamilselvan391396-prog.github.io"
    ).split(",")
    if origin.strip()
]

app = FastAPI(title="PhytoSense AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

SYSTEM_PROMPT = """You are PhytoSense AI, a careful plant-health assistant.
Help users understand plant symptoms, possible diseases, pests, nutrient issues,
watering, soil, and prevention. Be practical and concise. When evidence is uncertain,
give a short differential diagnosis and ask for useful details such as crop, location,
plant age, and symptom progression. For image assessments, describe only visible
evidence and state uncertainty. Do not claim a definitive diagnosis from one photo.
Recommend safe, low-risk steps first. Tell users to follow local agricultural guidance
and product labels before using pesticides or chemical treatments."""

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=20)

class ImageRequest(BaseModel):
    image_data: str = Field(min_length=20)
    question: str = Field(default="Please assess the visible plant symptoms.", max_length=4000)

def require_config():
    if not NVIDIA_API_KEY:
        raise HTTPException(status_code=503, detail="NVIDIA_API_KEY is not configured on the backend.")
    if not NVIDIA_MODEL or NVIDIA_MODEL == "SET_YOUR_NVIDIA_MODEL_ID":
        raise HTTPException(status_code=503, detail="Set NVIDIA_MODEL to an enabled model ID from NVIDIA API Catalog.")

async def nvidia_chat(messages: list[dict], max_tokens: int = 900):
    require_config()
    headers = {"Authorization": f"Bearer {NVIDIA_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": NVIDIA_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
        "temperature": 0.25,
        "max_tokens": max_tokens,
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                f"{NVIDIA_BASE_URL.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            )
        if response.is_error:
            detail = response.text[:1200]
            raise HTTPException(status_code=response.status_code, detail=f"NVIDIA API error: {detail}")
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="NVIDIA API request timed out.")
    except (KeyError, IndexError, ValueError):
        raise HTTPException(status_code=502, detail="Unexpected response from NVIDIA API.")

@app.get("/")
async def root():
    return {"service": "PhytoSense AI API", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/chat")
async def chat(request: ChatRequest):
    answer = await nvidia_chat([message.model_dump() for message in request.messages])
    return {"answer": answer}

@app.post("/analyze-image")
async def analyze_image(request: ImageRequest):
    require_config()
    if not request.image_data.startswith("data:image/") or ";base64," not in request.image_data:
        raise HTTPException(status_code=400, detail="Image must be provided as a base64 data URL.")
    try:
        header, encoded = request.image_data.split(",", 1)
        raw = base64.b64decode(encoded, validate=True)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image data.")
    if len(raw) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image is larger than 8 MB.")
    content_type = header[5:].split(";")[0]
    if content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        raise HTTPException(status_code=400, detail="Unsupported image type. Use JPEG, PNG, or WebP.")
    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": request.question + "\\n\\nAssess the visible plant symptoms, likely causes, confidence, and safe next steps."},
            {"type": "image_url", "image_url": {"url": request.image_data}},
        ],
    }]
    answer = await nvidia_chat(messages)
    return {"answer": answer}
