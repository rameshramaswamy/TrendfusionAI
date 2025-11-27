from celery.schedules import crontab

# Define the periodic tasks
beat_schedule = {
    "daily-trend-fetch": {
        "task": "src.worker.tasks.update_trend_digest",
        # Run every day at midnight (00:00)
        "schedule": crontab(hour=0, minute=0),
        # Argument: None
        "args": (),
    },
}