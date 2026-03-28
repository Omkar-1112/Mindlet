import os
from groq import Groq
import json
import random
from dotenv import load_dotenv

load_dotenv()
 
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
 
_client = None
 
def get_groq_client():
    global _client
    if _client is not None:
        return _client
    
    if not GROQ_API_KEY:
        print("WARNING: GROQ_API_KEY is missing from environment!")
        return None
        
    try:
        _client = Groq(api_key=GROQ_API_KEY)
        print("SUCCESS: Groq client initialized successfully.")
        return _client
    except Exception as e:
        print(f"ERROR: Failed to initialize Groq client: {e}")
        return None

GENERIC_PROFESSIONAL_QUESTIONS = [
    {
        "id": "dynamic_fallback_1",
        "label": "What are your primary professional tools?",
        "options": ["Desktop Software", "Cloud Platforms", "Communication Tools", "Physical Hardware"],
        "multiple": True
    },
    {
        "id": "dynamic_fallback_2",
        "label": "What is your biggest daily distraction?",
        "options": ["Unnecessary Meetings", "Social Media", "Environment Noise", "Task Overload"],
        "multiple": False
    },
    {
        "id": "dynamic_fallback_3",
        "label": "What kind of tasks help you refocus best?",
        "options": ["Quick Problem Solving", "Mindfulness/Breathing", "Physical Movement", "Educational Trivia"],
        "multiple": False
    }
]

BACKGROUND_PROMPTS = [
    "a logic puzzle or riddle",
    "a computer science trivia question",
    "a short coding debugging question (e.g. what is the output of this Python snippet?)",
    "a general knowledge trivia question",
    "a brief mindfulness or physical stretching task (with multiple choice options like 'A. Done', 'B. Skipped')"
]

async def generate_intervention(context: dict = None, user_profile: dict = None) -> dict:
    client = get_groq_client()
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

    role = user_profile.get('role', 'user')
    prompt = f"""
    You are an AI Focus Coach for a {role}.
    The {role} is currently showing signs of distraction.
    
    USER BEHAVIOR DATA:
    {behavior_str}
    
    USER PROFILE & PREFERENCES:
    {profile_str}
    
    Generate a quick, engaging cognitive reset task tailored to their skills and goals to gently pull their focus back.
    If they have specific skills, try to make the challenge relevant to those.
    Ensure the task is strictly aligned with their role: {role}. NEVER generate cross-domain tasks.
    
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
            model="llama-3.3-70b-versatile",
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
    client = get_groq_client()
    if not client:
        return {"insight": "Your focus is steady. Keep up the good work and remember to take short breaths!"}

    prompt = f"""
    You are an AI Focus Coach for a software developer. Analyze their recent productivity data and provide a SINGLE, short, highly actionable insight (max 2 sentences).
    No formatting, no conversational filler, just the insight string.

    Data:
    {json.dumps(analytics_data, indent=2)}
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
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


async def generate_onboarding_questions(role: str) -> list:
    """
    Generates 3-5 multiple-choice questions for a custom user role for onboarding.
    """
    client = get_groq_client()
    if not client:
        return GENERIC_PROFESSIONAL_QUESTIONS

    prompt = f"""
    You are an expert career and productivity coach.
    A user has identified their role as: "{role}".
    
    Generate 3 short, relevant multiple-choice questions to understand their specific productivity needs, skills, and challenges related to being a {role}.
    
    Each question should:
    1. Help determine what kind of "cognitive reset" tasks would be most relevant to them.
    2. Identify their professional tools or sub-specialties.
    3. Identify their common distraction or work patterns in this role.

    Output ONLY a JSON list of question objects in this exact format:
    [
      {{
        "id": "dynamic_q1",
        "label": "Question text?",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "multiple": false
      }},
      ...
    ]
    Do NOT include any other text, markdown, or backticks.
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "system", "content": "You are a helpful assistant that outputs only JSON."},
                     {"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        content = chat_completion.choices[0].message.content.strip()
        print(f"DEBUG LLM Raw Content: {content}")
        
        data = json.loads(content)
        
        # Robustly find a list of questions in the JSON response
        if isinstance(data, list):
            return data[:5]
        elif isinstance(data, dict):
            # Check if there's a key like 'questions' or just any list
            if "questions" in data and isinstance(data["questions"], list):
                return data["questions"][:5]
            for value in data.values():
                if isinstance(value, list):
                    return value[:5]
            
        return []
    except Exception as e:
        print(f"Error generating onboarding questions: {e}")
        return GENERIC_PROFESSIONAL_QUESTIONS

async def generate_daily_tasks(user_profile: dict) -> list:
    """
    Generates 3-5 personalized daily tasks based on user role, goal, and preferences.
    """
    client = get_groq_client()
    if not client:
        return [
            {"id": "task_1", "title": "Review daily goals", "duration": "10m", "type": "Planning"},
            {"id": "task_2", "title": "Deep work session", "duration": "60m", "type": "Core"},
            {"id": "task_3", "title": "Email/Comm triage", "duration": "30m", "type": "Admin"}
        ]

    role = user_profile.get("role", "Professional")
    goal = user_profile.get("goal", "Productivity")
    skills = user_profile.get("skills", [])
    pref = user_profile.get("task_preference", "Balanced")

    prompt = f"""
    You are an expert Productivity Coach.
    USER PROFILE:
    - Role: {role}
    - Goal: {goal}
    - Skills: {', '.join(skills) if skills else 'Not specified'}
    - Preference: {pref}

    Generate 3-5 high-impact daily tasks for this user.
    Tasks must be strictly relevant to a {role}. NO generic advice.
    If the user is a Developer, tasks should be coding/system/ops related.
    If the user is a Designer, tasks should be UI/UX/creative related.

    Output ONLY a JSON list of objects:
    [
      {{
        "title": "Task title",
        "duration": "Duration (e.g. 30m, 1h)",
        "type": "Category (e.g. Deep Work, Learning, Admin)"
      }},
      ...
    ]
    No markdown, just JSON.
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "system", "content": "You are a helpful assistant that outputs only JSON."},
                     {"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        content = chat_completion.choices[0].message.content.strip()
        data = json.loads(content)
        
        if isinstance(data, list):
            return data
        elif isinstance(data, dict):
            for v in data.values():
                if isinstance(v, list):
                    return v
        return []
    except Exception as e:
        print(f"Error generating daily tasks: {e}")
        return []

async def chat_with_coach(query: str, context: dict) -> str:
    """
    Handles conversational AI logic for the Focus Coach.
    """
    client = get_groq_client()
    if not client:
        return "I'm here to help, but the AI connection is currently down. Try again later!"

    user_profile = context.get("user_profile", {})
    recent_activity = context.get("recent_history", "No recent history.")
    
    prompt = f"""
    You are the MindLet AI Focus Coach. Your goal is to keep the user productive, mindful, and focused.
    
    USER PROFILE:
    - Role: {user_profile.get('role', 'User')}
    - Goal: {user_profile.get('goal', 'Focus')}
    
    RECENT ACTIVITY:
    {recent_activity}

    USER QUERY: "{query}"

    Provide a short, encouraging, and highly actionable response.
    If they ask for a task, suggest one. If they feel distracted, give focus advice.
    Stay in character as an expert coach. Max 3 sentences.
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.8,
            max_tokens=150
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error in coach chat: {e}")
        return "Focus stay strong! Try to minimize distractions for the next 20 minutes."
