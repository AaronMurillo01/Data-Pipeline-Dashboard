import random
import threading
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from app.models import db, Pipeline, PipelineRun, StageRun, Alert

scheduler = BackgroundScheduler(daemon=True)
_lock = threading.Lock()

ERROR_MESSAGES = [
    "ConnectionError: Database connection pool exhausted after 30s timeout",
    "ValueError: Column 'amount' contains null values, expected 0",
    "TimeoutError: Source API did not respond within 60s",
    "IntegrityError: Duplicate key violation on target table",
    "SchemaError: Column count mismatch in source file",
    "MemoryError: DataFrame exceeded memory limit during operation",
]


def simulate_pipeline_run(app):
    with app.app_context():
        with _lock:
            active_pipelines = Pipeline.query.filter_by(is_active=True).all()
            if not active_pipelines:
                return

            pipeline = random.choice(active_pipelines)
            stages = pipeline.stages
            if not stages:
                return

            now = datetime.utcnow()
            failed = random.random() < pipeline.failure_rate
            fail_at_stage = random.randint(0, len(stages) - 1) if failed else -1

            run = PipelineRun(
                pipeline_id=pipeline.id,
                status='running',
                started_at=now,
            )
            db.session.add(run)
            db.session.flush()

            total_duration = 0
            for i, stage in enumerate(stages):
                stage_duration = random.randint(800, 6000)
                stage_start = now + timedelta(milliseconds=total_duration)

                if i <= fail_at_stage or not failed:
                    stage_status = 'failed' if (failed and i == fail_at_stage) else 'success'
                    sr = StageRun(
                        stage_id=stage.id,
                        pipeline_run_id=run.id,
                        status=stage_status,
                        started_at=stage_start,
                        finished_at=stage_start + timedelta(milliseconds=stage_duration),
                        records_processed=random.randint(500, 250000) if stage_status == 'success' else random.randint(0, 100),
                        error_message=random.choice(ERROR_MESSAGES) if stage_status == 'failed' else None,
                    )
                    total_duration += stage_duration
                else:
                    sr = StageRun(
                        stage_id=stage.id,
                        pipeline_run_id=run.id,
                        status='skipped',
                        records_processed=0,
                    )
                db.session.add(sr)

            run.status = 'failed' if failed else 'success'
            run.finished_at = now + timedelta(milliseconds=total_duration)
            run.duration_ms = total_duration

            if failed:
                alert = Alert(
                    pipeline_id=pipeline.id,
                    severity=random.choice(['warning', 'critical']),
                    message=f"Pipeline '{pipeline.name}' failed at stage '{stages[fail_at_stage].name}'",
                    created_at=run.finished_at,
                )
                db.session.add(alert)

            db.session.commit()


def init_scheduler(app):
    if not app.config.get('SCHEDULER_ENABLED', True):
        return

    interval = app.config.get('SIMULATION_INTERVAL_SECONDS', 60)
    scheduler.add_job(
        simulate_pipeline_run,
        'interval',
        seconds=interval,
        args=[app],
        id='pipeline_simulator',
        replace_existing=True,
    )
    scheduler.start()
