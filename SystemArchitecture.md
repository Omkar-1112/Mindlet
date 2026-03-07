# System Architecture

## Behavior-Aware AI Productivity Operating System

---

# 1. Overview

The **Behavior-Aware AI Productivity System** is a mobile-based intelligent productivity platform designed to detect and prevent user distraction in real time.

The system analyzes smartphone usage patterns using a **machine learning model trained on temporal behavioral features**. When distraction risk is detected, the system generates AI-powered productivity interventions.

The goal is to create a **behavior-aware AI assistant that supports sustained focus and habit formation**.

---

# 2. Architecture Summary

The system follows a **Client → Intelligence Layer → Data Layer** architecture.

```
React Native Mobile App
        ↓
Usage Monitoring Engine
        ↓
Behavior Window Buffer (5 minutes)
        ↓
Feature Packet Generator
        ↓
FastAPI Backend (Intelligence Hub)
        ↓
ML Distraction Prediction Engine
        ↓
LLM Intervention Generator (Groq / Llama-3)
        ↓
MongoDB Data Storage
```

---

# 3. Core System Components

## 3.1 Mobile Application Layer

The mobile application acts as the **sensor and interaction layer**.

It performs the following responsibilities:

* Monitor smartphone usage behavior
* Generate behavioral feature packets
* Display AI interventions
* Provide gamified productivity dashboard

### Technologies

* React Native
* Android UsageStatsManager
* Foreground monitoring service

### Data Collected

The application collects **usage metadata only**, including:

* Foreground application
* Session duration
* App switching frequency
* Notification count
* Screen unlock events

Example raw usage event:

```
{
  "app_package": "com.instagram.android",
  "category": "Social",
  "duration": 180,
  "timestamp": "20:43"
}
```

---

# 4. Behavioral Window Analysis

Instead of analyzing a single event, the system evaluates a **rolling 5-minute window of behavior**.

This allows the model to detect **attention drift patterns**.

Example behavior window:

```
Minute 1 → Slack
Minute 2 → Chrome
Minute 3 → WhatsApp
Minute 4 → Instagram
Minute 5 → Instagram
```

The mobile application aggregates these events into a feature vector.

---

# 5. Feature Engineering

Every **60 seconds**, the mobile app sends a feature packet to the backend.

### Feature Vector

```
hour_of_day
day_of_week
social_usage_last_5min
social_ratio
app_switch_rate
notification_spike
unlock_count
avg_session_last_5min
focus_trend
```

### Feature Descriptions

| Feature                | Description                               |
| ---------------------- | ----------------------------------------- |
| social_usage_last_5min | Total social media time in last 5 minutes |
| social_ratio           | Ratio of social usage to total usage      |
| app_switch_rate        | Number of application switches            |
| notification_spike     | Sudden increase in notifications          |
| unlock_count           | Frequency of device unlocking             |
| avg_session_last_5min  | Average session duration                  |
| focus_trend            | Indicator of improving or degrading focus |

---

# 6. Backend Intelligence Layer

The backend acts as the **central intelligence hub** of the system.

### Technology Stack

* Python
* FastAPI
* PyTorch model inference
* MongoDB

Responsibilities include:

* Receiving behavioral feature packets
* Running distraction predictions
* Triggering AI interventions
* Storing behavioral history
* Generating productivity analytics

---

# 7. Machine Learning Prediction Engine

The system uses a **RandomForest classifier trained on temporal behavioral features**.

### Model File

```
/ml_models/distraction_model_temporal.pt
```

### Prediction Output

```
{
  "prediction": 1,
  "probability": 0.82
}
```

### Label Definitions

```
0 → Productive
1 → Distraction Risk
```

The model analyzes recent behavior to determine whether the user’s focus is degrading.

---

# 8. Distraction Prediction Workflow

```
User interacts with smartphone
        ↓
Usage monitoring collects events
        ↓
Sliding window stores recent activity
        ↓
Feature packet generated
        ↓
Packet sent to FastAPI backend
        ↓
ML model predicts distraction risk
        ↓
If risk exceeds threshold
        ↓
LLM generates recovery task
        ↓
Overlay intervention shown
        ↓
User completes challenge
        ↓
XP and focus score updated
```

---

# 9. AI Intervention Engine

The system integrates a **large language model** to generate context-aware productivity tasks.

### LLM Provider

Groq API

### Model

Llama-3

### Responsibilities

* Generate productivity challenges
* Provide focus coaching
* Create daily learning tasks

Example intervention:

```
Focus Reset Challenge

Which SQL clause filters aggregated results?

A HAVING
B WHERE
C ORDER BY
D LIMIT
```

---

# 10. Gamification System

To encourage behavior change, the system includes a gamification engine.

### Metrics Tracked

* XP points
* Focus streak
* Tasks completed
* Distractions avoided

Example dashboard output:

```
LEVEL 7 – STRATEGIST

XP: 2340
Focus Today: 3h 20m
Missions Completed: 5
Distractions Avoided: 12
```

---

# 11. Task Validation Engine

The system validates whether productivity tasks are genuinely completed.

Example validation rule:

Task:

```
Read documentation for 20 minutes
```

Validation condition:

```
foreground_app_category = productivity
duration >= 20 minutes
```

If validation succeeds, XP is granted.

---

# 12. Data Layer (MongoDB)

MongoDB is used to store behavioral data and system state.

### Collections

#### users

```
user_id
profile
goal
schedule
level
xp
streak
focus_score
```

#### task_logs

```
task_id
user_id
task_text
created_at
completed_at
validation_status
```

#### focus_history

```
user_id
timestamp
prediction
app_category
session_duration
```

#### distraction_logs

```
user_id
timestamp
app_name
intervention_triggered
intervention_completed
```

---

# 13. Security and Privacy

The system follows privacy-first design principles.

### Safeguards

* HTTPS encrypted communication
* JWT authentication
* No keystroke logging
* No personal content monitoring
* Only app usage metadata stored

---

# 14. Project Structure

```
ai_productivity_system/

backend/
│
├── main.py
├── routes/
│   └── predict_distraction.py
│
├── ml_engine/
│   └── predictor.py
│
├── ml_models/
│   └── distraction_model_temporal.pt
│
├── llm/
│   └── groq_client.py
│
├── analytics/
│   └── focus_report.py
│
├── database/
│   └── mongodb.py
│
└── schemas/
    └── feature_packet.py


mobile_app/

react_native_app/

components/
screens/
services/
```

---

# 15. Future Enhancements

Potential improvements include:

* Sequence models (LSTM / Transformer-based prediction)
* Personalized habit modeling
* Adaptive intervention difficulty
* Reinforcement learning for behavior optimization

---

# Conclusion

The Behavior-Aware AI Productivity System represents a new category of productivity tools.

Instead of blocking distractions, the system **understands behavioral signals that lead to distraction and intervenes intelligently**, acting as a real-time AI focus coach.
