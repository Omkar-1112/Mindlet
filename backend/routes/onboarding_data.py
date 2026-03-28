BASE_QUESTIONS = [
    {
        "id": "primary_goal",
        "label": "What is your primary goal?",
        "options": ["Master a new skill", "Finish a project", "Reduce screen time", "Improve deep work", "Consistent habit formation"],
        "multiple": False
    },
    {
        "id": "focus_hours",
        "label": "Target daily focus hours?",
        "options": ["1-2 hours", "3-4 hours", "5-6 hours", "7+ hours"],
        "multiple": False
    },
    {
        "id": "productive_time",
        "label": "When are you most productive?",
        "options": ["Early Morning", "Late Morning", "Afternoon", "Evening", "Late Night"],
        "multiple": False
    },
    {
        "id": "distraction_apps",
        "label": "Which apps distract you most?",
        "options": ["Instagram", "YouTube", "TikTok", "WhatsApp", "Reddit", "Games"],
        "multiple": True
    },
    {
        "id": "phone_check_frequency",
        "label": "How often do you check your phone?",
        "options": ["Every 5-10 mins", "Every 30 mins", "Once an hour", "Rarely"],
        "multiple": False
    }
]

ROLE_SPECIFIC_QUESTIONS = {
    "Software Engineer": [
        {
            "id": "primary_tech_stack",
            "label": "What is your primary tech stack?",
            "options": ["Frontend (React/Vue)", "Backend (Node/Python/Go)", "Mobile (RN/Flutter/Swift)", "Cloud/DevOps"],
            "multiple": False
        },
        {
            "id": "coding_challenge_pref",
            "label": "Preferred coding challenge type?",
            "options": ["Data Structures", "Algorithm Puzzles", "System Design", "Debugging Tasks"],
            "multiple": False
        },
        {
            "id": "learning_priority",
            "label": "What are you learning currently?",
            "options": ["New Language", "AI/ML Integration", "Architecture Patterns", "Testing/QA"],
            "multiple": True
        }
    ],
    "Data Analyst": [
        {
            "id": "primary_tools",
            "label": "What tools do you use most?",
            "options": ["SQL", "Python/R", "Tableau/PowerBI", "Excel/Statistics"],
            "multiple": True
        },
        {
            "id": "analysis_focus",
            "label": "Main area of analysis?",
            "options": ["Business Growth", "Technical Metrics", "User Behavior", "Financial Modeling"],
            "multiple": False
        }
    ],
    "Designer": [
        {
            "id": "design_field",
            "label": "Your design specialization?",
            "options": ["UI/UX Design", "Graphic Design", "3D Modeling", "Motion Design"],
            "multiple": False
        },
        {
            "id": "creative_tools",
            "label": "Favorite creative tools?",
            "options": ["Figma/Adobe XD", "Photoshop/Illustrator", "Blender/C4D", "After Effects"],
            "multiple": True
        }
    ],
    "Student": [
        {
            "id": "study_subjects",
            "label": "Current areas of study?",
            "options": ["STEM", "Humanities/Arts", "Business/Law", "Medical/Science"],
            "multiple": True
        },
        {
            "id": "exam_prep",
            "label": "Are you preparing for an exam?",
            "options": ["Yes, coming soon", "No, general learning", "Planning for next year"],
            "multiple": False
        }
    ]
}
