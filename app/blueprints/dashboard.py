import json
import time
from datetime import datetime, timedelta

from flask import Blueprint, render_template, Response, stream_with_context
from flask_login import login_required

from app.models import db, Pipeline, PipelineRun, Alert, StageRun

dashboard_bp = Blueprint('dashboard', __name__)


def get_sparkline_data(pipeline_id, days=14):
    """Get daily success rates for sparkline SVG."""
    now = datetime.utcnow()
    points = []
    for i in range(days, 0, -1):
        day_start = now - timedelta(days=i)
        day_end = now - timedelta(days=i - 1)
        runs = PipelineRun.query.filter(
            PipelineRun.pipeline_id == pipeline_id,
            PipelineRun.started_at >= day_start,
            PipelineRun.started_at < day_end,
        ).all()
        if runs:
            success = sum(1 for r in runs if r.status == 'success')
            points.append(success / len(runs) * 100)
        else:
            points.append(100)
    return points


@dashboard_bp.route('/')
@login_required
def index():
    pipelines = Pipeline.query.all()

    total_pipelines = len(pipelines)
    now = datetime.utcnow()
    day_ago = now - timedelta(hours=24)

    recent_runs = PipelineRun.query.filter(PipelineRun.started_at >= day_ago).all()
    total_recent = len(recent_runs)
    success_recent = sum(1 for r in recent_runs if r.status == 'success')
    success_rate = round(success_recent / total_recent * 100, 1) if total_recent else 100.0

    all_durations = [r.duration_ms for r in recent_runs if r.duration_ms]
    avg_duration = round(sum(all_durations) / len(all_durations) / 1000, 1) if all_durations else 0

    active_alerts = Alert.query.filter_by(acknowledged=False).count()

    pipeline_data = []
    for p in pipelines:
        last_run = p.runs.first()
        sparkline = get_sparkline_data(p.id)

        p_runs_24h = [r for r in recent_runs if r.pipeline_id == p.id]
        p_success = sum(1 for r in p_runs_24h if r.status == 'success')
        p_rate = round(p_success / len(p_runs_24h) * 100, 1) if p_runs_24h else 100.0
        p_durations = [r.duration_ms for r in p_runs_24h if r.duration_ms]
        p_avg = round(sum(p_durations) / len(p_durations) / 1000, 1) if p_durations else 0

        pipeline_data.append({
            'pipeline': p,
            'last_run': last_run,
            'sparkline': sparkline,
            'success_rate': p_rate,
            'avg_duration': p_avg,
        })

    return render_template('dashboard.html',
                           total_pipelines=total_pipelines,
                           success_rate=success_rate,
                           avg_duration=avg_duration,
                           active_alerts=active_alerts,
                           pipeline_data=pipeline_data)


@dashboard_bp.route('/stream')
@login_required
def stream():
    def event_stream():
        while True:
            now = datetime.utcnow()
            day_ago = now - timedelta(hours=24)

            recent_runs = PipelineRun.query.filter(PipelineRun.started_at >= day_ago).all()
            total_recent = len(recent_runs)
            success_recent = sum(1 for r in recent_runs if r.status == 'success')
            success_rate = round(success_recent / total_recent * 100, 1) if total_recent else 100.0
            all_durations = [r.duration_ms for r in recent_runs if r.duration_ms]
            avg_duration = round(sum(all_durations) / len(all_durations) / 1000, 1) if all_durations else 0
            active_alerts = Alert.query.filter_by(acknowledged=False).count()

            pipelines = Pipeline.query.all()
            pipe_list = []
            for p in pipelines:
                last_run = p.runs.first()
                p_runs_24h = [r for r in recent_runs if r.pipeline_id == p.id]
                p_success = sum(1 for r in p_runs_24h if r.status == 'success')
                p_rate = round(p_success / len(p_runs_24h) * 100, 1) if p_runs_24h else 100.0

                pipe_list.append({
                    'id': p.id,
                    'name': p.name,
                    'is_active': p.is_active,
                    'last_status': last_run.status if last_run else 'pending',
                    'last_run_time': last_run.started_at.strftime('%Y-%m-%d %H:%M:%S') if last_run else None,
                    'success_rate': p_rate,
                })

            # Check for new unacknowledged alerts
            new_alerts = Alert.query.filter_by(acknowledged=False).order_by(Alert.created_at.desc()).limit(5).all()
            alert_list = [{
                'id': a.id,
                'severity': a.severity,
                'message': a.message,
                'created_at': a.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'pipeline_name': a.pipeline.name,
            } for a in new_alerts]

            data = {
                'kpi': {
                    'total_pipelines': len(pipelines),
                    'success_rate': success_rate,
                    'avg_duration': avg_duration,
                    'active_alerts': active_alerts,
                },
                'pipelines': pipe_list,
                'alerts': alert_list,
            }
            yield f"data: {json.dumps(data)}\n\n"
            time.sleep(5)

    return Response(
        stream_with_context(event_stream()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
        }
    )
