from typing import Dict, Any, List

def generate_user_context(onboarding_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transforms raw onboarding answers into a structured user_context object.
    """
    role = onboarding_data.get("role", "Unknown")
    goal = onboarding_data.get("primary_goal", "")
    
    # Extract skills - could be from predefined roles or dynamic ones
    skills = []
    if "primary_tech_stack" in onboarding_data:
        skills.append(onboarding_data["primary_tech_stack"])
    if "learning_priority" in onboarding_data:
        skills.extend(onboarding_data["learning_priority"])
    if "primary_tools" in onboarding_data:
        skills.extend(onboarding_data["primary_tools"])
    if "creative_tools" in onboarding_data:
        skills.extend(onboarding_data["creative_tools"])
    if "study_subjects" in onboarding_data:
        skills.extend(onboarding_data["study_subjects"])
        
    # If LLM generated dynamic questions, they might have specific IDs like 'dynamic_q1'
    # For simplicity, we can collect any other list/string as potential skills or interests
    # but the requirement is to have a structured context.
    
    distractions = onboarding_data.get("distraction_apps", [])
    task_preference = onboarding_data.get("task_preference", "General")
    task_duration = onboarding_data.get("task_duration", "5 minutes")
    
    return {
        "role": role,
        "goal": goal,
        "skills": list(set(skills)), # Unique skills
        "distractions": distractions if isinstance(distractions, list) else [distractions],
        "task_preference": task_preference,
        "task_duration": task_duration
    }
