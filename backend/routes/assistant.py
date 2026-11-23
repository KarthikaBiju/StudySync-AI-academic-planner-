"""AI Study Assistant API with robust context-aware rule-based intelligence."""
import os
from datetime import datetime, timedelta
from typing import Any, Dict

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from models import (
    Assignment,
    Examination,
    RevisionRecord,
    StudySession,
    Subject,
    Topic,
)
from algorithms.recommendations import RecommendationEngine
from utils.auth import current_user_id
from utils.errors import ApiError

bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")


def _generate_rule_based_reply(query: str, user_id: int) -> Dict[str, Any]:
    """Generates structured, highly personalized answers using actual student database records."""
    q = query.lower()
    now = datetime.now()

    subjects = Subject.query.filter_by(user_id=user_id, is_archived=False).all()
    exams = Examination.query.filter_by(user_id=user_id).filter(Examination.exam_date >= now).order_by(Examination.exam_date.asc()).all()
    assignments = Assignment.query.filter_by(user_id=user_id).filter(Assignment.status != "completed").order_by(Assignment.deadline.asc()).all()
    missed_sessions = StudySession.query.filter_by(user_id=user_id, status="missed").all()
    due_revisions = RevisionRecord.query.filter_by(user_id=user_id).filter(RevisionRecord.next_revision_at <= now).all()

    # 1. "What should I study today?"
    if any(k in q for k in ["what should i study", "study today", "what to study", "next study"]):
        if due_revisions:
            r = due_revisions[0]
            top_name = r.topic.name if r.topic else "key topic"
            sub_name = r.topic.subject.name if (r.topic and r.topic.subject) else "your subject"
            reply = (
                f"Your highest priority right now is **{top_name}** ({sub_name}). "
                f"Its spaced repetition retention interval has elapsed. Spending 30 minutes on active recall "
                f"today will yield the highest memory reinforcement."
            )
            action = {"type": "navigate", "route": "/revisions", "label": "Start Revision"}
        elif exams:
            e = exams[0]
            days_left = max(0, int((e.exam_date - now).total_seconds() / 86400))
            reply = (
                f"You have an upcoming examination: **{e.title}** ({e.subject.name if e.subject else 'Subject'}) "
                f"in **{days_left} days** ({e.exam_date.strftime('%a, %b %d')}). "
                f"I recommend dedicating 1 to 2 hours of focused problem-solving to {e.subject.name if e.subject else 'this subject'} today."
            )
            action = {"type": "navigate", "route": "/timetables", "label": "View Schedule"}
        elif subjects:
            top_sub = max(subjects, key=lambda s: s.difficulty + s.priority)
            reply = (
                f"Based on subject difficulty and priority ratings, focus on **{top_sub.name}** "
                f"(Difficulty: {top_sub.difficulty}/5, Priority: {top_sub.priority}/5). "
                f"Work on an incomplete chapter or practice exercise."
            )
            action = {"type": "navigate", "route": "/subjects", "label": "View Chapters"}
        else:
            reply = "You haven't added any subjects yet! Head to the Academic Profile to add your courses and chapters."
            action = {"type": "navigate", "route": "/subjects", "label": "Add Subjects"}

        return {"answer": reply, "action": action}

    # 2. "Which subject should I prioritize?"
    if any(k in q for k in ["prioritize", "priority", "more attention", "focus on"]):
        if not subjects:
            return {"answer": "No active subjects found. Please add subjects to analyze priorities.", "action": None}

        scored_subs = []
        for s in subjects:
            sub_exams = [e for e in exams if e.subject_id == s.id]
            exam_boost = 2.0 if sub_exams else 1.0
            score = (s.difficulty * 1.3 + s.priority * 1.0) * exam_boost
            scored_subs.append((score, s, bool(sub_exams)))

        scored_subs.sort(key=lambda x: x[0], reverse=True)
        top = scored_subs[0][1]
        has_exam = scored_subs[0][2]

        reply = (
            f"You should prioritize **{top.name}**.\n\n"
            f"- **Difficulty:** {top.difficulty}/5\n"
            f"- **Importance:** {top.priority}/5\n"
            f"- **Upcoming Exam:** {'Yes (High urgency boost)' if has_exam else 'None immediate'}\n\n"
            f"Allocate at least {round((top.target_weekly_hours or 4.0), 1)} hours this week to keep pace."
        )
        return {"answer": reply, "action": {"type": "navigate", "route": "/timetable-generator", "label": "Adjust Timetable"}}

    # 3. "I missed sessions. Can you reorganize my timetable?"
    if any(k in q for k in ["missed", "reorganize", "reschedule", "catch up"]):
        if not missed_sessions:
            reply = (
                "Great news: You currently have **0 missed sessions**! Your timetable is on track. "
                "If you need to change your available hours or add an assignment, I can regenerate your schedule smoothly."
            )
            action = {"type": "navigate", "route": "/timetables", "label": "View Calendar"}
        else:
            count = len(missed_sessions)
            sub_names = list({s.subject.name for s in missed_sessions if s.subject})
            reply = (
                f"You have **{count} missed session{'s' if count != 1 else ''}** in {', '.join(sub_names)}. "
                f"I can re-optimize your week using minimal-churn adaptive scheduling. "
                f"This will find replacement slots without overloading any single day. "
                f"Would you like to review the proposed replacement slots?"
            )
            action = {"type": "action", "action_id": "trigger_reschedule", "label": "Review Reschedule Proposal"}
        return {"answer": reply, "action": action}

    # 4. "How should I prepare for upcoming examinations?"
    if any(k in q for k in ["exam", "examination", "prepare"]):
        if not exams:
            reply = "You don't have any exams registered right now. You can add semester, internal, or practical exams in the Examination Planner."
            action = {"type": "navigate", "route": "/examinations", "label": "Add Exam"}
        else:
            exam_bullets = []
            for e in exams[:3]:
                d = max(0, int((e.exam_date - now).total_seconds() / 86400))
                exam_bullets.append(f"- **{e.title}** ({e.subject.name if e.subject else 'Subject'}): in **{d} days** ({e.exam_date.strftime('%b %d')})")

            reply = (
                f"Here are your upcoming examinations:\n"
                + "\n".join(exam_bullets) + "\n\n"
                f"**Recommended Strategy:**\n"
                f"1. Break subjects into subtopics with the Spaced Repetition Planner.\n"
                f"2. Solve at least 2 past exam papers under timed conditions.\n"
                f"3. Do not cram: our CP-SAT scheduler balances daily limits to prevent cognitive fatigue."
            )
            action = {"type": "navigate", "route": "/examinations", "label": "Open Exam Planner"}
        return {"answer": reply, "action": action}

    # 5. "Which topics have I not revised?"
    if any(k in q for k in ["revised", "revision", "forget", "recall"]):
        unrevised_topics = (
            Topic.query.filter_by(user_id=user_id)
            .filter(~Topic.revisions.any())
            .limit(5)
            .all()
        )
        if unrevised_topics:
            names = [f"• {t.name} ({t.subject.name if t.subject else 'Subject'})" for t in unrevised_topics]
            reply = (
                f"You have topics that have never been revised through spaced repetition:\n"
                + "\n".join(names) + "\n\n"
                f"Log a quick self-assessment (1 to 5) after reviewing to establish your retention curve."
            )
            action = {"type": "navigate", "route": "/revisions", "label": "Open Revision Planner"}
        else:
            reply = "All your current active topics have recorded revision entries! Keep checking the Revision Due tab daily."
            action = {"type": "navigate", "route": "/revisions", "label": "Check Due Revisions"}
        return {"answer": reply, "action": action}

    # 6. Default fallback / workload balance
    active_count = len(subjects)
    pending_tasks = len(assignments)
    reply = (
        f"I'm your StudySync AI Academic Assistant. Here is your current academic overview:\n"
        f"- **Active Subjects:** {active_count}\n"
        f"- **Pending Assignments:** {pending_tasks}\n"
        f"- **Upcoming Exams:** {len(exams)}\n"
        f"- **Missed Sessions:** {len(missed_sessions)}\n\n"
        f"You can ask me what to study today, how to balance your workload, or request to reschedule missed study sessions."
    )
    return {"answer": reply, "action": {"type": "navigate", "route": "/analytics", "label": "View Analytics"}}


@bp.post("/chat")
@jwt_required()
def chat_assistant():
    uid = current_user_id()
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        raise ApiError("Message cannot be empty", 400)

    # Contextual rule-based assistant
    result = _generate_rule_based_reply(message, uid)
    return jsonify({
        "reply": result["answer"],
        "action": result.get("action"),
        "timestamp": datetime.now().isoformat(),
    })
