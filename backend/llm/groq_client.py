import os
from groq import Groq
import json
import random

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

try:
    client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
except Exception:
    client = None

BACKGROUND_PROMPTS = [
    "a logic puzzle or riddle",
    "a computer science trivia question",
    "a short coding debugging question (e.g. what is the output of this Python snippet?)",
    "a general knowledge trivia question",
    "a brief mindfulness or physical stretching task (with multiple choice options like 'A. Done', 'B. Skipped')"
]

async def generate_intervention(context: dict = None, user_profile: dict = None) -> dict:
    if not client:
        # Return fallback intervention if Groq is not configured
        return {
            "title": "Focus Reset Challenge",
            "question": "Which SQL clause filters aggregated results?",
            "options": ["A. HAVING", "B. WHERE", "C. ORDER BY", "D. LIMIT"],
            "correct_option": "A. HAVING"
        }
    
    challenge_type = random.choice(BACKGROUND_PROMPTS)
    
    # Behavior Context
    behavior_str = "No specific behavioral data."
    if context:
        behavior_str = f"""
        - Time: Hour {context.get('hour_of_day', 'N/A')}, Day {context.get('day_of_week', 'N/A')}
        - Social Media Usage (last 5m): {context.get('social_usage_last_5min', 'N/A')} mins
        - App Switch Rate: {context.get('app_switch_rate', 'N/A')}
        - Focus Trend: {context.get('focus_trend', 'N/A')}
        """
    
    # User Profile (Personalization)
    profile_str = "No specific user profile available."
    if user_profile:
        profile_str = f"""
        - Role: {user_profile.get('role', 'N/A')}
        - Goal: {user_profile.get('goal', 'N/A')}
        - Skills: {', '.join(user_profile.get('skills', [])) if user_profile.get('skills') else 'N/A'}
        - Task Preference: {user_profile.get('task_preference', 'N/A')}
        - Preferred Duration: {user_profile.get('task_duration', 'N/A')}
        """

    prompt = f"""
    You are an AI Focus Coach for a software developer.
    The developer is currently showing signs of distraction.
    
    USER BEHAVIOR DATA:
    {behavior_str}
    
    USER PROFILE & PREFERENCES:
    {profile_str}
    
    Generate a quick, engaging cognitive reset task tailored to their skills and goals to gently pull their focus back.
    If they have specific skills (like SQL, Python, etc.), try to make the challenge relevant to those.
    
    The challenge type should be: {challenge_type}.
    
    Output only valid JSON in this exact format, with NO OTHER TEXT. Do not add markdown formatting or backticks around the JSON.
    {{
      "title": "Personalized Focus Reset",
      "question": "<the question text>",
      "options": ["A. <option 1>", "B. <option 2>", "C. <option 3>", "D. <option 4>"],
      "correct_option": "<the exact string of the correct option exactly as it appears in the options array>"
    }}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-8b-8192",
            temperature=0.8,
            response_format={"type": "json_object"}
        )
        content = chat_completion.choices[0].message.content.strip()
        response_json = json.loads(content)
        return response_json
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return {
            "title": "Breathing Reset",
            "question": "Take 3 deep breaths before returning to work.",
            "options": ["A. Done", "B. Ignore", "C. Maybe later", "D. Need more time"],
            "correct_option": "A. Done"
        }

async def generate_weekly_insights(analytics_data: dict) -> dict:
    if not client:
        return {"insight": "Your focus is steady. Keep up the good work and remember to take short breaks!"}

    prompt = f"""
    You are an AI Focus Coach for a software developer. Analyze their recent productivity data and provide a SINGLE, short, highly actionable insight (max 2 sentences).
    No formatting, no conversational filler, just the insight string.

    Data:
    {json.dumps(analytics_data, indent=2)}
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-8b-8192",
            temperature=0.7,
            max_tokens=100
        )
        content = chat_completion.choices[0].message.content.strip()
        # Remove quotes if the LLM wrapped the response
        if content.startswith('"') and content.endswith('"'):
             content = content[1:-1]
        return {"insight": content}
    except Exception as e:
        print(f"Error calling Groq API for insights: {e}")
        return {"insight": "Maintain steady deep work blocks and minimize context switching today."}
