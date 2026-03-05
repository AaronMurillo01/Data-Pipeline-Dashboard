from flask import Blueprint, render_template
from flask_login import login_required

from app.models import Pipeline, PipelineRun, StageRun

pipelines_bp = Blueprint('pipelines', __name__)


@pipelines_bp.route('/pipeline/<int:pipeline_id>')
@login_required
def detail(pipeline_id):
    pipeline = Pipeline.query.get_or_404(pipeline_id)
    stages = pipeline.stages
    runs = pipeline.runs.limit(50).all()

    last_run = runs[0] if runs else None
    last_stage_statuses = {}
    if last_run:
        for sr in last_run.stage_runs:
            last_stage_statuses[sr.stage_id] = sr.status

    # Duration trend data (last 30 runs)
    duration_runs = runs[:30]
    duration_labels = [r.started_at.strftime('%m/%d %H:%M') for r in reversed(duration_runs)]
    duration_values = [round(r.duration_ms / 1000, 1) if r.duration_ms else 0 for r in reversed(duration_runs)]

    # Records processed per run (sum all stage runs)
    records_labels = []
    records_values = []
    for r in reversed(duration_runs):
        records_labels.append(r.started_at.strftime('%m/%d %H:%M'))
        total_records = sum(sr.records_processed or 0 for sr in r.stage_runs)
        records_values.append(total_records)

    # Stats
    total_runs = len(runs)
    success_runs = sum(1 for r in runs if r.status == 'success')
    failure_rate = round((total_runs - success_runs) / total_runs * 100, 1) if total_runs else 0
    durations = [r.duration_ms for r in runs if r.duration_ms]
    avg_duration = round(sum(durations) / len(durations) / 1000, 1) if durations else 0
    total_records = sum(
        sum(sr.records_processed or 0 for sr in r.stage_runs)
        for r in runs
    )

    return render_template('pipeline_detail.html',
                           pipeline=pipeline,
                           stages=stages,
                           runs=runs,
                           last_stage_statuses=last_stage_statuses,
                           duration_labels=duration_labels,
                           duration_values=duration_values,
                           records_labels=records_labels,
                           records_values=records_values,
                           total_runs=total_runs,
                           failure_rate=failure_rate,
                           avg_duration=avg_duration,
                           total_records=total_records)
