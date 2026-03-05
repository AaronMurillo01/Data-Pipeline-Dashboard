import random
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app.models import db, User, Pipeline, PipelineRun, Stage, StageRun, Alert

PIPELINE_DEFS = [
    {
        'name': 'User Analytics ETL',
        'description': 'Extracts user behavior data from clickstream, transforms into aggregated metrics, loads into analytics warehouse.',
        'schedule': 'Every 6 hours',
        'stages': ['Extract Clickstream', 'Transform Metrics', 'Load Warehouse', 'Validate Counts'],
    },
    {
        'name': 'Payment Processing',
        'description': 'Processes daily payment transactions, reconciles with bank feeds, and generates settlement reports.',
        'schedule': 'Daily at 02:00',
        'stages': ['Extract Transactions', 'Transform Reconcile', 'Load Ledger', 'Validate Balances'],
    },
    {
        'name': 'Inventory Sync',
        'description': 'Synchronizes inventory levels across warehouses, updates stock counts, and triggers reorder alerts.',
        'schedule': 'Every 30 minutes',
        'stages': ['Extract Stock Levels', 'Transform Aggregation', 'Load Inventory DB', 'Validate Thresholds'],
    },
    {
        'name': 'Customer 360 Builder',
        'description': 'Merges customer data from CRM, support tickets, and purchase history into unified profiles.',
        'schedule': 'Daily at 04:00',
        'stages': ['Extract CRM Data', 'Transform Profile Merge', 'Load Profile Store', 'Validate Completeness'],
    },
    {
        'name': 'Log Aggregation Pipeline',
        'description': 'Collects application logs from multiple services, parses and indexes for searchability.',
        'schedule': 'Every 15 minutes',
        'stages': ['Extract Logs', 'Transform Parse', 'Load Search Index', 'Validate Schema'],
    },
    {
        'name': 'ML Feature Store Refresh',
        'description': 'Computes and refreshes machine learning feature vectors from raw data sources for model inference.',
        'schedule': 'Every 2 hours',
        'stages': ['Extract Raw Features', 'Transform Feature Eng', 'Load Feature Store', 'Validate Distributions'],
    },
]

STAGE_TYPE_MAP = {
    'Extract': 'extract',
    'Transform': 'transform',
    'Load': 'load',
    'Validate': 'validate',
}

ERROR_MESSAGES = [
    "ConnectionError: Database connection pool exhausted after 30s timeout",
    "ValueError: Column 'amount' contains 23 null values, expected 0",
    "TimeoutError: Source API did not respond within 60s",
    "IntegrityError: Duplicate key violation on 'user_id' in target table",
    "SchemaError: Expected 12 columns but received 11 in source file",
    "MemoryError: DataFrame exceeded 4GB memory limit during pivot operation",
    "AuthenticationError: API token expired, refresh failed",
    "DataQualityError: 15.2% of records failed validation rules",
]


def seed_database():
    if Pipeline.query.first():
        return

    # Create default admin user
    admin = User(
        username='admin',
        password_hash=generate_password_hash('admin')
    )
    db.session.add(admin)

    now = datetime.utcnow()

    for pdef in PIPELINE_DEFS:
        pipeline = Pipeline(
            name=pdef['name'],
            description=pdef['description'],
            schedule=pdef['schedule'],
            created_at=now - timedelta(days=90),
            is_active=True,
            failure_rate=random.uniform(0.05, 0.20),
        )
        db.session.add(pipeline)
        db.session.flush()

        stages = []
        for i, stage_name in enumerate(pdef['stages']):
            stage_type = 'extract'
            for key, val in STAGE_TYPE_MAP.items():
                if stage_name.startswith(key) or key in stage_name:
                    stage_type = val
                    break
            stage = Stage(
                pipeline_id=pipeline.id,
                name=stage_name,
                order=i,
                stage_type=stage_type,
            )
            db.session.add(stage)
            stages.append(stage)

        db.session.flush()

        # Generate 30 days of runs (2-4 runs per day depending on schedule)
        runs_per_day = 4 if 'minutes' in pdef['schedule'] else 2 if 'hours' in pdef['schedule'] else 1
        for day_offset in range(30, 0, -1):
            for run_idx in range(runs_per_day):
                run_time = now - timedelta(days=day_offset, hours=run_idx * (24 // max(runs_per_day, 1)))
                failed = random.random() < pipeline.failure_rate
                fail_at_stage = random.randint(0, len(stages) - 1) if failed else -1

                base_duration = random.randint(8000, 45000)
                run_duration = 0

                run = PipelineRun(
                    pipeline_id=pipeline.id,
                    status='failed' if failed else 'success',
                    started_at=run_time,
                )
                db.session.add(run)
                db.session.flush()

                for j, stage in enumerate(stages):
                    stage_duration = random.randint(1500, 12000)
                    stage_start = run_time + timedelta(milliseconds=run_duration)

                    if j <= fail_at_stage or not failed:
                        stage_status = 'failed' if (failed and j == fail_at_stage) else 'success'
                        sr = StageRun(
                            stage_id=stage.id,
                            pipeline_run_id=run.id,
                            status=stage_status,
                            started_at=stage_start,
                            finished_at=stage_start + timedelta(milliseconds=stage_duration),
                            records_processed=random.randint(1000, 500000) if stage_status == 'success' else random.randint(0, 500),
                            error_message=random.choice(ERROR_MESSAGES) if stage_status == 'failed' else None,
                        )
                        run_duration += stage_duration
                    else:
                        sr = StageRun(
                            stage_id=stage.id,
                            pipeline_run_id=run.id,
                            status='skipped',
                            started_at=None,
                            finished_at=None,
                            records_processed=0,
                        )
                    db.session.add(sr)

                run.finished_at = run_time + timedelta(milliseconds=run_duration)
                run.duration_ms = run_duration

                if failed:
                    severity = random.choice(['warning', 'critical'])
                    alert = Alert(
                        pipeline_id=pipeline.id,
                        severity=severity,
                        message=f"Pipeline '{pipeline.name}' failed at stage '{stages[fail_at_stage].name}'",
                        created_at=run.finished_at,
                        acknowledged=random.random() < 0.7,
                    )
                    db.session.add(alert)

        # Add a few info alerts
        for _ in range(random.randint(1, 3)):
            alert = Alert(
                pipeline_id=pipeline.id,
                severity='info',
                message=f"Pipeline '{pipeline.name}' completed with warnings: slow source response time",
                created_at=now - timedelta(days=random.randint(1, 15), hours=random.randint(0, 23)),
                acknowledged=random.random() < 0.5,
            )
            db.session.add(alert)

    db.session.commit()
