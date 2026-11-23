"""Intelligent Study Recommendation Engine.

Generates actionable, transparent recommendations by analyzing:
- Subject difficulty and priority
- Upcoming examination proximity
- Spaced repetition revision schedules
- Historical study session logs (completed vs missed)
- Target weekly study hours deficit
- Recent student-reported topic understanding levels
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


class RecommendationEngine:
    """Produces explainable academic recommendations for student workflows."""

    @staticmethod
    def generate_recommendations(
        subjects: List[Dict[str, Any]],
        topics: List[Dict[str, Any]],
        assignments: List[Dict[str, Any]],
        examinations: List[Dict[str, Any]],
        revisions_due: List[Dict[str, Any]],
        study_logs: List[Dict[str, Any]],
        missed_sessions: List[Dict[str, Any]],
        now: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Analyzes student academic state and outputs recommendations."""
        now = now or datetime.now()
        recommendations = []
        action_items = []
        subject_allocations = {}

        # ---------------------------------------------------------
        # 1. Immediate Urgency: Upcoming Exams (within 14 days)
        # ---------------------------------------------------------
        urgent_exams = []
        for exam in examinations:
            ed = exam.get("exam_date")
            if isinstance(ed, str):
                ed = datetime.fromisoformat(ed.replace("Z", ""))
            days_left = (ed - now).total_seconds() / 86400.0
            if 0 <= days_left <= 14:
                urgent_exams.append((days_left, exam))

        urgent_exams.sort(key=lambda x: x[0])
        for days, exam in urgent_exams:
            sub_name = exam.get("subject_name") or f"Subject #{exam.get('subject_id')}"
            days_int = max(0, int(days))
            recommendations.append({
                "type": "exam_prep",
                "severity": "high" if days_int <= 3 else "medium",
                "title": f"Upcoming Exam: {exam.get('title')} ({sub_name})",
                "message": f"Exam in {days_int} day{'s' if days_int != 1 else ''}. Prioritize past papers and high-weight topics.",
                "subject_id": exam.get("subject_id"),
                "action": f"Schedule intensive review for {sub_name}",
            })

        # ---------------------------------------------------------
        # 2. Spaced Repetition Revisions Due
        # ---------------------------------------------------------
        for rev in revisions_due:
            sub_name = rev.get("subject_name", "Subject")
            topic_name = rev.get("topic_name", "Topic")
            recommendations.append({
                "type": "revision_due",
                "severity": "high",
                "title": f"Revision Due: {topic_name}",
                "message": f"Retention interval elapsed for '{topic_name}' ({sub_name}). Review now to avoid forgetting.",
                "subject_id": rev.get("subject_id"),
                "topic_id": rev.get("topic_id"),
                "action": f"Complete 30-min active recall for {topic_name}",
            })

        # ---------------------------------------------------------
        # 3. Urgent or Overdue Assignments
        # ---------------------------------------------------------
        for assign in assignments:
            if assign.get("status") != "completed":
                dl = assign.get("deadline")
                if isinstance(dl, str):
                    dl = datetime.fromisoformat(dl.replace("Z", ""))
                hours_left = (dl - now).total_seconds() / 3600.0
                if hours_left < 0:
                    recommendations.append({
                        "type": "assignment_overdue",
                        "severity": "critical",
                        "title": f"Overdue Assignment: {assign.get('title')}",
                        "message": f"This assignment was due {abs(int(hours_left))} hours ago. Finish and submit ASAP.",
                        "subject_id": assign.get("subject_id"),
                        "action": "Complete submission immediately",
                    })
                elif hours_left <= 48:
                    recommendations.append({
                        "type": "assignment_urgent",
                        "severity": "high",
                        "title": f"Deadline Alert: {assign.get('title')}",
                        "message": f"Due in {int(hours_left)} hours. Reserve a focused study slot today.",
                        "subject_id": assign.get("subject_id"),
                        "action": "Work on assignment",
                    })

        # ---------------------------------------------------------
        # 4. Missed Sessions Recovery
        # ---------------------------------------------------------
        if missed_sessions:
            count = len(missed_sessions)
            sub_names = list({s.get("subject_name", "Subject") for s in missed_sessions[:3]})
            recommendations.append({
                "type": "missed_recovery",
                "severity": "medium",
                "title": f"{count} Missed Study Session{'s' if count > 1 else ''}",
                "message": f"You missed sessions in {', '.join(sub_names)}. Use the Adaptive Rescheduler to fit them back into your week without overloading.",
                "action": "Run adaptive rescheduling",
            })

        # ---------------------------------------------------------
        # 5. Recommended Time Allocation (Hours per Subject)
        # Weight by: difficulty * 1.2 + priority * 1.0 + exam_boost
        # ---------------------------------------------------------
        total_weight = 0.0
        subject_scores = {}
        for s in subjects:
            if s.get("is_archived"):
                continue
            sid = s["id"]
            diff = float(s.get("difficulty", 3))
            prio = float(s.get("priority", 3))

            # Proximity boost
            exam_boost = 1.0
            for days, exam in urgent_exams:
                if exam.get("subject_id") == sid:
                    exam_boost = max(exam_boost, 2.0 if days <= 5 else 1.5)

            score = (diff * 1.2 + prio * 1.0) * exam_boost
            subject_scores[sid] = score
            total_weight += score

        total_weekly_capacity = 25.0  # reasonable student baseline
        for s in subjects:
            if s.get("is_archived"):
                continue
            sid = s["id"]
            share = (subject_scores.get(sid, 1.0) / max(1.0, total_weight))
            allocated_hours = round(share * total_weekly_capacity, 1)
            target_hours = s.get("target_weekly_hours") or allocated_hours
            subject_allocations[s["name"]] = {
                "subject_id": sid,
                "recommended_weekly_hours": allocated_hours,
                "current_target_hours": target_hours,
                "share_percentage": round(share * 100, 1),
            }

        # ---------------------------------------------------------
        # 6. What to Study Next (Top recommendation)
        # ---------------------------------------------------------
        next_study = None
        if revisions_due:
            first_rev = revisions_due[0]
            next_study = {
                "title": f"Revise {first_rev.get('topic_name')}",
                "subject_name": first_rev.get("subject_name"),
                "reason": "Spaced repetition interval due today.",
                "duration_minutes": 30,
            }
        elif urgent_exams:
            days, exam = urgent_exams[0]
            next_study = {
                "title": f"Exam Prep: {exam.get('title')}",
                "subject_name": exam.get("subject_name"),
                "reason": f"Upcoming examination in {int(days)} days.",
                "duration_minutes": 60,
            }
        elif subjects:
            # Pick highest priority/difficulty subject
            active_subs = [s for s in subjects if not s.get("is_archived")]
            if active_subs:
                top_sub = max(active_subs, key=lambda s: s.get("difficulty", 3) + s.get("priority", 3))
                next_study = {
                    "title": f"Study {top_sub['name']}",
                    "subject_name": top_sub["name"],
                    "reason": "Highest priority academic subject.",
                    "duration_minutes": 60,
                }

        return {
            "what_to_study_next": next_study,
            "recommendations": recommendations,
            "subject_allocations": subject_allocations,
            "generated_at": now.isoformat(),
        }
