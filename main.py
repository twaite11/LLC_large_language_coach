import os
import time
import uuid
import asyncio
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from dotenv import load_dotenv

# --- GOOGLE GENAI LIBRARIES ---
from google import genai
from google.genai import types

# --- VECTOR DB ---
import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings

# --- LOCAL MODULES ---
from database import User, get_db, verify_password, get_password_hash

# --- 0. CONFIGURATION & ENV ---
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing from .env file")

# Security Config
SECRET_KEY = os.getenv("SECRET_KEY", "CHANGE_THIS_TO_A_LONG_RANDOM_STRING_IN_PROD")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

# Initialize Client
client = genai.Client(api_key=GOOGLE_API_KEY, http_options={'api_version': 'v1alpha'})

app = FastAPI(title="CEO Alignment Engine (Production Ready)")

# CORS Security
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 1. ASYNC HELPER & RETRY LOGIC ---

async def run_in_thread(func, *args):
    """Runs a synchronous blocking function in a separate thread."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, func, *args)

async def call_gemini_with_retry(model, contents, retries=3):
    """Robust wrapper for API calls with exponential backoff."""
    delay = 1
    for attempt in range(retries):
        try:
            # We run the actual API call in a thread so we don't block the server
            response = await run_in_thread(
                lambda: client.models.generate_content(model=model, contents=contents)
            )
            return response
        except Exception as e:
            if attempt == retries - 1:
                raise e
            await asyncio.sleep(delay)
            delay *= 2  # Exponential backoff (1s, 2s, 4s...)

# --- 2. CUSTOM GEMINI EMBEDDING WRAPPER ---
class GeminiEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: Documents) -> Embeddings:
        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=input,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
        )
        return [e.values for e in response.embeddings]

    def embed_query(self, input: str) -> List[float]:
        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=[input],
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")
        )
        return response.embeddings[0].values

# --- 3. VECTOR MEMORY SETUP ---
chroma_client = chromadb.PersistentClient(path="./ceo_memory_db")
gemini_ef = GeminiEmbeddingFunction()
collection = chroma_client.get_or_create_collection(
    name="ceo_chats",
    embedding_function=gemini_ef
)

# --- 4. ROBUST AUTHENTICATION (JWT) ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Validates the JWT and returns the user object."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # In a high-traffic app, you might cache this user lookup
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

@app.post("/register")
def register(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    try:
        # Validate password length before hashing
        if len(form_data.password) > 200:
            raise HTTPException(status_code=400, detail="Password is too long (maximum 200 characters)")
        if len(form_data.password) < 3:
            raise HTTPException(status_code=400, detail="Password is too short (minimum 3 characters)")
        
        user_exists = db.query(User).filter(User.username == form_data.username).first()
        if user_exists:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        new_user = User(
            username=form_data.username,
            hashed_password=get_password_hash(form_data.password)
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {"message": "Account created. You may now login."}
    except HTTPException:
        raise
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- 5. CORE FEATURES (ASYNC) ---

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat_endpoint(request: ChatRequest, current_user: User = Depends(get_current_user)):
    user_id = current_user.username  # Now securely retrieved from JWT
    
    # A. RECALL (RAG) - Async
    # Embed query in thread
    query_vector = await run_in_thread(gemini_ef.embed_query, request.message)
    
    # Query DB in thread
    results = await run_in_thread(
        lambda: collection.query(
            query_embeddings=[query_vector],
            n_results=3,
            where={"user_id": user_id}
        )
    )
    context_text = "\n".join(results['documents'][0]) if results['documents'][0] else "No prior context."

    # B. MULTI-AGENT ORCHESTRATION
    
    health_persona = "You are an expert in Bio-Hacking, Health, and Nutrition. Be scientific, concise, and actionable."
    exec_persona = "You are a veteran Executive Coach. Focus on strategy, OKRs, and leverage. Be direct."
    rel_persona = "You are an expert in Psychology and Relationships. Focus on emotional intelligence and balance."

    async def get_expert_opinion(persona, role_name):
        try:
            resp = await call_gemini_with_retry(
                model="gemini-2.5-flash",
                contents=[types.Content(parts=[
                    types.Part(text=f"SYSTEM: {persona}"),
                    types.Part(text=f"CONTEXT: {context_text}"),
                    types.Part(text=f"USER QUERY: {request.message}\n\nProvide 2-3 sentences of expert advice.")
                ])]
            )
            return f"[{role_name}]: {resp.text}"
        except Exception as e:
            return f"[{role_name}]: (Unavailable)"

    # C. PARALLEL EXECUTION
    # This runs all 3 agents at the SAME time
    health_task = get_expert_opinion(health_persona, "Health & Wellness")
    exec_task = get_expert_opinion(exec_persona, "Executive Strategy")
    rel_task = get_expert_opinion(rel_persona, "Relationships")

    expert_results = await asyncio.gather(health_task, exec_task, rel_task)
    expert_inputs = "\n\n".join(expert_results)

    # D. CHIEF OF STAFF SYNTHESIS
    system_instruction = """
    You are the User's 'Chief of Staff'. You have just consulted with a board of three experts.
    Synthesize their advice into a single, cohesive strategic response. 
    Do not simply list their points; weave them into a unified plan.
    """

    try:
        response = await call_gemini_with_retry(
            model="gemini-2.5-flash",
            contents=[
                types.Content(
                    parts=[
                        types.Part(text=f"SYSTEM: {system_instruction}"),
                        types.Part(text=f"CONTEXT: {context_text}"),
                        types.Part(text=f"BOARD OPINIONS:\n{expert_inputs}"),
                        types.Part(text=f"USER: {request.message}")
                    ]
                )
            ]
        )
        ai_reply = response.text
    except Exception as e:
        return {"response": f"System Error: {str(e)}", "context": context_text}

    # E. MEMORIZE (Async)
    log_entry = f"User: {request.message} | Chief of Staff: {ai_reply}"
    await run_in_thread(
        lambda: collection.add(
            documents=[log_entry],
            metadatas=[{"user_id": user_id, "timestamp": str(time.time()), "type": "chat"}],
            ids=[str(uuid.uuid4())]
        )
    )
    
    return {"response": ai_reply, "context_used": context_text}

@app.post("/daily-alignment")
async def generate_alignment(current_user: User = Depends(get_current_user)):
    user_id = current_user.username
    
    results = await run_in_thread(
        lambda: collection.get(where={"user_id": user_id}, limit=15)
    )
    history_dump = "\n".join(results['documents'])
    
    prompt = f"""
    Analyze the recent history of this CEO's thoughts:
    {history_dump}
    
    Output a DAILY ALIGNMENT PROTOCOL.
    Format specifically as:
    ## 🛑 STOP
    (What are they wasting time on?)
    ## 🚀 START
    (What is the highest leverage action today?)
    ## 🔭 VISION CHECK
    (Are they drifting from their core goals?)
    """
    
    response = await call_gemini_with_retry(
        model="gemini-2.5-flash",
        contents=[types.Content(parts=[types.Part(text=prompt)])]
    )
    
    return {"alignment_plan": response.text}