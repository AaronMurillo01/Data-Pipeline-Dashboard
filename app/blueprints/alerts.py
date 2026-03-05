from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required

from app.models import db, Alert

alerts_bp = Blueprint('alerts', __name__)


@alerts_bp.route('/alerts')
@login_required
def index():
    severity_filter = request.args.get('severity', 'all')
    query = Alert.query.order_by(Alert.created_at.desc())
    if severity_filter != 'all':
        query = query.filter_by(severity=severity_filter)
    alerts = query.limit(100).all()
    return render_template('alerts.html', alerts=alerts, current_filter=severity_filter)


@alerts_bp.route('/alerts/<int:alert_id>/acknowledge', methods=['POST'])
@login_required
def acknowledge(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.acknowledged = True
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok'})
    return redirect(url_for('alerts.index'))


@alerts_bp.route('/alerts/acknowledge-all', methods=['POST'])
@login_required
def acknowledge_all():
    Alert.query.filter_by(acknowledged=False).update({'acknowledged': True})
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok'})
    return redirect(url_for('alerts.index'))
