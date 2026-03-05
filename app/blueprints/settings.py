from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required

from app.models import db, Pipeline

settings_bp = Blueprint('settings', __name__)


@settings_bp.route('/settings')
@login_required
def index():
    pipelines = Pipeline.query.all()
    return render_template('settings.html', pipelines=pipelines)


@settings_bp.route('/settings/pipeline/<int:pipeline_id>/toggle', methods=['POST'])
@login_required
def toggle_pipeline(pipeline_id):
    pipeline = Pipeline.query.get_or_404(pipeline_id)
    pipeline.is_active = not pipeline.is_active
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok', 'is_active': pipeline.is_active})
    return redirect(url_for('settings.index'))


@settings_bp.route('/settings/pipeline/<int:pipeline_id>/failure-rate', methods=['POST'])
@login_required
def update_failure_rate(pipeline_id):
    pipeline = Pipeline.query.get_or_404(pipeline_id)
    rate = request.json.get('rate', 0.12) if request.is_json else float(request.form.get('rate', 0.12))
    pipeline.failure_rate = max(0.0, min(1.0, rate))
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok', 'failure_rate': pipeline.failure_rate})
    return redirect(url_for('settings.index'))
