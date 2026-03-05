import time
from datetime import datetime, timedelta

from flask import Blueprint, jsonify

from app.models import Pipeline, PipelineRun, Alert

api_bp = Blueprint('api', __name__, url_prefix='/api')

_start_time = time.time()


@api_bp.route('/health')
def health():
    now = datetime.utcnow()
    day_ago = now - timedelta(hours=24)

    pipelines = Pipeline.query.all()
    active = sum(1 for p in pipelines if p.is_active)

    recent = PipelineRun.query.filter(PipelineRun.started_at >= day_ago).all()
    success = sum(1 for r in recent if r.status == 'success')
    rate = round(success / len(recent) * 100, 1) if recent else 100.0

    last_run = PipelineRun.query.order_by(PipelineRun.started_at.desc()).first()

    critical = Alert.query.filter_by(severity='critical', acknowledged=False).count()
    warning = Alert.query.filter_by(severity='warning', acknowledged=False).count()
    info = Alert.query.filter_by(severity='info', acknowledged=False).count()

    return jsonify({
        'status': 'operational',
        'uptime_seconds': round(time.time() - _start_time),
        'pipelines': {
            'total': len(pipelines),
            'active': active,
            'success_rate_24h': rate,
        },
        'last_run': last_run.started_at.isoformat() + 'Z' if last_run else None,
        'alerts': {
            'critical': critical,
            'warning': warning,
            'info': info,
        },
    })
