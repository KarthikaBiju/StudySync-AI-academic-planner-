def register_blueprints(app):
    from routes import (
        analytics,
        assignments,
        assistant,
        auth,
        availability,
        examinations,
        logs,
        notifications,
        profile,
        reschedule,
        revisions,
        subjects,
        timetables,
    )
    for module in (
        auth,
        profile,
        subjects,
        availability,
        assignments,
        examinations,
        timetables,
        reschedule,
        revisions,
        notifications,
        analytics,
        assistant,
        logs,
    ):
        app.register_blueprint(module.bp)
