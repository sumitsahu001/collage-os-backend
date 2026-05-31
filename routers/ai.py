from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from ..services.gemini_service import gemini_service
from ..services.rag_service import rag_service

router = APIRouter(prefix="/api/ai", tags=["AI"])

class QuizAnswers(BaseModel):
    chill_pref: float  # 1-5
    academic_pref: float  # 1-5
    sports_pref: float  # 1-5
    aesthetics_pref: float  # 1-5
    party_pref: float  # 1-5
    major_interest: str
    custom_notes: Optional[str] = ""

class ChatMessage(BaseModel):
    role: str  # "user" or "model" / "assistant"
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

@router.post("/match")
async def match_colleges_quiz(answers: QuizAnswers):
    """
    Match student to Bhopal colleges using Gemini logic over the list of colleges.
    """
    # 1. Fetch all colleges (mock or DB) to pass as context
    colleges_list = []
    if rag_service.supabase:
        try:
            response = rag_service.supabase.table("colleges").select("*").execute()
            colleges_list = response.data
        except Exception:
            pass

    if not colleges_list:
        # Fallback to local import list in colleges.py router
        from .colleges import MOCK_COLLEGES
        # Serialize UUID/datetime for prompt context
        colleges_list = [
            {
                "name": c["name"],
                "acronym": c["acronym"],
                "description": c["description"],
                "location": c["location"],
                "vibe_scores": c["vibe_scores"],
                "overall_rating": c["overall_rating"]
            }
            for c in MOCK_COLLEGES
        ]

    # 2. Build Gen Z tailored recommendation prompt
    prompt = f"""
    You are a college counselor designed for Gen Z students in Bhopal, India.
    Match the user's preferences to the colleges listed below. Give a personalized recommendation report.
    Use Gen Z terms (e.g., 'no cap', 'slay', 'vibe check', 'finance bro', 'coding nerd', 'chilled out').
    
    Student Preferences:
    - Chill level priority: {answers.chill_pref}/5
    - Academic pressure endurance: {answers.academic_pref}/5
    - Sports culture priority: {answers.sports_pref}/5
    - Campus aesthetics (Insta-worthiness) priority: {answers.aesthetics_pref}/5
    - Party & fest scene priority: {answers.party_pref}/5
    - Major interest: {answers.major_interest}
    - Additional notes: {answers.custom_notes}

    Colleges in Bhopal Context:
    {colleges_list}

    Return a clean JSON-parsable output or text format with:
    1. "top_match": Acronym of the best matching college.
    2. "match_percentage": Estimated percentage (e.g., 92%).
    3. "reasoning": A 3-sentence Gen Z style explanation.
    4. "tips": One pro-tip for surviving in this college.
    
    Format the response as clear markdown structure so the UI can parse it.
    """

    system_instruction = "You are a witty Gen Z AI matchmaker assistant for college exploration in Bhopal."
    response = await gemini_service.generate_chat_response(prompt, system_instruction=system_instruction)
    
    return {"recommendation": response}

@router.post("/chat")
async def chat_bot(request: ChatRequest):
    """
    RAG-enabled chat router. Searches for colleges matching the user's latest query,
    enriches the context, and sends to Gemini 2.5 Pro.
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Empty conversation messages.")

    latest_query = request.messages[-1].content
    
    # 1. Fetch relevant colleges via RAG
    semantic_results = await rag_service.get_recommended_colleges(latest_query, limit=2)
    
    # 2. Construct conversation history context
    history_str = ""
    for msg in request.messages[:-1]:
        history_str += f"{msg.role.capitalize()}: {msg.content}\n"
        
    prompt = f"""
    You are 'CollegeOS Bhopal Bot' — a helpful, modern AI college finder assistant for Gen Z students looking for colleges in Bhopal, India.
    
    Here is some relevant college context retrieved from our vector database:
    {semantic_results}
    
    Recent Chat History:
    {history_str}
    
    User current message: {latest_query}
    
    Answer the user's message using the retrieved context when appropriate. Be conversational, direct, and slightly casual (uses modern college lingo, but stay helpful and accurate).
    """

    system_instruction = "You are CollegeOS Bhopal Bot, a smart college recommendation advisor for Bhopal."
    bot_response = await gemini_service.generate_chat_response(prompt, system_instruction=system_instruction)

    return {"response": bot_response}
