"""
Celery configuration and app initialization
"""
from celery import Celery
from celery.schedules import crontab
from src.config import settings

# Initialize Celery app
celery_app = Celery(
    "rod_platform",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    worker_prefetch_multiplier=1,
    beat_scheduler="celery.beat:PersistentScheduler",
)

# Periodic tasks (Beat schedule)
celery_app.conf.beat_schedule = {
    # Reup Worker - Poll Facebook every 5 minutes
    "poll-facebook-posts": {
        "task": "src.workers.reup_worker.poll_facebook_posts",
        "schedule": settings.WORKER_POLL_INTERVAL_SECONDS,  # 5 minutes
    },
    
    # Summary Worker - At 11:00, 16:00, 21:00
    "summary-11am": {
        "task": "src.workers.summary_worker.process_all_summaries",
        "schedule": crontab(hour=11, minute=0),
    },
    "summary-4pm": {
        "task": "src.workers.summary_worker.process_all_summaries",
        "schedule": crontab(hour=16, minute=0),
    },
    "summary-9pm": {
        "task": "src.workers.summary_worker.process_all_summaries",
        "schedule": crontab(hour=21, minute=0),
    },
    
    # Sync engagement stats every hour
    "sync-post-stats": {
        "task": "src.workers.post_worker.sync_all_post_stats",
        "schedule": crontab(minute=0),  # Every hour
    },
}
