from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import io
import json

# 🔹 Gemini
import google.generativeai as genai

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# ===== Removed MongoDB connection (for demo use) =====
# mongo_url = os.environ['MONGO_URL']
# client = AsyncIOMotorClient(mongo_url)
# db = client[os.environ['DB_NAME']]

# Temporary in-memory user store
users_db = {}

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
JWT_SECRET = os.environ.get('JWT_SECRET', 'demo_secret')
JWT_ALGORITHM = os.environ.get('JWT_ALGORITHM', 'HS256')
JWT_EXPIRATION_HOURS = int(os.environ.get('JWT_EXPIRATION_HOURS', 24))

# 🔹 Gemini LLM
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    logging.warning("GEMINI_API_KEY not found in .env - chatbot will use fallbacks only")
genai.configure(api_key=api_key)
gemini_model = genai.GenerativeModel("gemini-pro")
logging.info("Gemini model initialized successfully")

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# ============= Models =============

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    theme: str = "calm"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    message: str
    response: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatRequest(BaseModel):
    message: str

class Quote(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    author: str
    category: str

class CommunityPost(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    content: str
    is_anonymous: bool = True
    likes: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_flagged: bool = False

class CommunityPostCreate(BaseModel):
    content: str
    is_anonymous: bool = True

class Flashcard(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    topic: str
    question: str
    answer: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class FlashcardRequest(BaseModel):
    topic: str
    content: str

class ThemeUpdate(BaseModel):
    theme: str

class AnalyticsData(BaseModel):
    total_screen_time: int = 0
    toxic_content_detected: int = 0
    positive_interactions: int = 0
    wellness_streak: int = 0

# ============= Helper Functions =============

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    data.update({"exp": expire})
    return jwt.encode(data, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email = payload.get("sub")
        user_doc = users_db.get(email)
        if not user_doc:
            raise HTTPException(status_code=401, detail="User not found")
        return User(**user_doc)
    except:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# ============= Auth Routes =============

@api_router.post("/auth/signup", response_model=Token)
async def signup(user_data: UserCreate):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = hash_password(user_data.password)
    user = User(email=user_data.email, name=user_data.name)
    user_dict = user.model_dump()
    user_dict["password"] = hashed_password
    user_dict["created_at"] = user_dict["created_at"].isoformat()

    # Store in-memory
    users_db[user_data.email] = user_dict

    access_token = create_access_token({"sub": user.email})
    return Token(access_token=access_token, token_type="bearer", user=user)

@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    user_doc = users_db.get(credentials.email)
    if not user_doc or not verify_password(credentials.password, user_doc["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user = User(**user_doc)
    access_token = create_access_token({"sub": user.email})
    return Token(access_token=access_token, token_type="bearer", user=user)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@api_router.patch("/auth/theme")
async def update_theme(theme_data: ThemeUpdate, current_user: User = Depends(get_current_user)):
    if current_user.email not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    users_db[current_user.email]["theme"] = theme_data.theme
    return {"message": "Theme updated successfully", "theme": theme_data.theme}

# 🔹 Gemini-powered toxicity check
async def check_toxicity(text: str) -> dict:
    prompt = f"""
    Analyze the text below and return JSON:
    {{ "is_toxic": true/false, "reason": "brief reason" }}

    Text:
    {text}
    """
    try:
        response = gemini_model.generate_content(prompt)
        return json.loads(response.text)
    except:
        return {"is_toxic": False, "reason": "Unable to analyze"}

# ============= Wellness Quotes =============

@api_router.get("/wellness/quotes")
async def get_quotes():
    # Hardcoded demo quotes (in production, fetch from DB or generate with Gemini)
    quotes = [
        {"id": "1", "text": "The greatest glory in living lies not in never falling, but in rising every time we fall.", "author": "Nelson Mandela", "category": "Resilience"},
        {"id": "2", "text": "The way to get started is to quit talking and begin doing.", "author": "Walt Disney", "category": "Action"},
        {"id": "3", "text": "Your time is limited, so don't waste it living someone else's life.", "author": "Steve Jobs", "category": "Purpose"},
        {"id": "4", "text": "If life were predictable it would cease to be life, and be without flavor.", "author": "Eleanor Roosevelt", "category": "Adaptability"},
        {"id": "5", "text": "If you look at what you have in life, you'll always have more.", "author": "Oprah Winfrey", "category": "Gratitude"}
    ]
    return {"quotes": quotes}

# ============= Wellness Chat =============

@api_router.post("/wellness/chat")
async def chat_with_bot(request: ChatRequest):
    prompt = f"You are a compassionate mental wellness companion. Respond empathetically to: {request.message}"
    logging.info(f"Attempting Gemini response for message: {request.message[:50]}...")
    try:
        response = gemini_model.generate_content(prompt).text.strip()
        if not response:
            raise ValueError("Empty response from Gemini")
        logging.info("Gemini response successful")
    except Exception as e:
        import traceback
        logging.error(f"Gemini chat error: {type(e).__name__}: {str(e)}. Full traceback: {traceback.format_exc()}. Prompt: {prompt}")
        # Dynamic fallback based on message for better conversation feel
        fallback_responses = {
            "bad": "It's okay to have bad days—acknowledge your feelings without judgment. Try a deep breath or short walk to shift your mood. What made today feel bad?",
            "lazy": "Feeling lazy at work is common—try breaking tasks into small steps or taking a short walk to reset. What part of work feels overwhelming?",
            "friend": "It's natural to miss friends from the past. Reflecting on those memories can be bittersweet—perhaps reach out if it feels right, or cherish the good times. What specifically are you remembering?",
            "default": "I'm here to listen and support you. Sharing what's on your mind can be a great first step toward feeling better. What's been going on?"
        }
        message_lower = request.message.lower()
        if "bad" in message_lower:
            response = fallback_responses["bad"]
        elif "lazy" in message_lower or "work" in message_lower:
            response = fallback_responses["lazy"]
        elif "friend" in message_lower or "remember" in message_lower or "talk" in message_lower or "miss" in message_lower:
            response = fallback_responses["friend"]
        else:
            response = fallback_responses["default"]

    # Skip DB insert (demo)
    return {"response": response}

# ============= Flashcards =============

@api_router.post("/learning/flashcards/generate")
async def generate_flashcards(request: FlashcardRequest, current_user: User = Depends(get_current_user)):
    prompt = f"""
    Generate 5 flashcards as JSON:
    Topic: {request.topic}
    Content: {request.content}
    """
    try:
        response = gemini_model.generate_content(prompt)
        flashcards_data = json.loads(response.text)
    except:
        flashcards_data = [{"question": "What is the topic?", "answer": request.topic}]

    flashcards = []
    for fc in flashcards_data:
        card = Flashcard(
            user_id=current_user.id,
            topic=request.topic,
            question=fc["question"],
            answer=fc["answer"]
        )
        flashcards.append(card)

    return {"flashcards": flashcards, "count": len(flashcards)}

# ============= Base Route =============

@api_router.get("/")
async def root():
    return {"message": "MindEase API v1.0 (Demo Mode)", "status": "active"}

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    pass  # no Mongo client to close in demo mode
