import csv
import io
from datetime import datetime

from flask import Blueprint, Response
from flask_login import login_required

from app.models import Pipeline, PipelineRun

export_bp = Blueprint('export', __name__)


@export_bp.route('/export/pipeline/<int:pipeline_id>/csv')
@login_required
def export_csv(pipeline_id):
    pipeline = Pipeline.query.get_or_404(pipeline_id)
    runs = pipeline.runs.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Run ID', 'Status', 'Started At', 'Finished At', 'Duration (s)', 'Stages', 'Records Processed'])

    for run in runs:
        total_records = sum(sr.records_processed or 0 for sr in run.stage_runs)
        stage_summary = ' -> '.join(
            f"{sr.stage.name}({sr.status})" for sr in run.stage_runs
        )
        writer.writerow([
            run.id,
            run.status,
            run.started_at.strftime('%Y-%m-%d %H:%M:%S') if run.started_at else '',
            run.finished_at.strftime('%Y-%m-%d %H:%M:%S') if run.finished_at else '',
            round(run.duration_ms / 1000, 1) if run.duration_ms else '',
            stage_summary,
            total_records,
        ])

    output.seek(0)
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    filename = f"{pipeline.name.replace(' ', '_')}_runs_{timestamp}.csv"

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'}
    )
