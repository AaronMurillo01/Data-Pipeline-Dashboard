from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)


class Pipeline(db.Model):
    __tablename__ = 'pipelines'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    schedule = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    failure_rate = db.Column(db.Float, default=0.12)

    runs = db.relationship('PipelineRun', backref='pipeline', lazy='dynamic',
                           order_by='PipelineRun.started_at.desc()')
    stages = db.relationship('Stage', backref='pipeline', lazy='select',
                             order_by='Stage.order')
    alerts = db.relationship('Alert', backref='pipeline', lazy='dynamic',
                             order_by='Alert.created_at.desc()')


class PipelineRun(db.Model):
    __tablename__ = 'pipeline_runs'
    id = db.Column(db.Integer, primary_key=True)
    pipeline_id = db.Column(db.Integer, db.ForeignKey('pipelines.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, running, success, failed
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    finished_at = db.Column(db.DateTime)
    duration_ms = db.Column(db.Integer)

    stage_runs = db.relationship('StageRun', backref='pipeline_run', lazy='select',
                                 order_by='StageRun.started_at')


class Stage(db.Model):
    __tablename__ = 'stages'
    id = db.Column(db.Integer, primary_key=True)
    pipeline_id = db.Column(db.Integer, db.ForeignKey('pipelines.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    stage_type = db.Column(db.String(20))  # extract, transform, load, validate

    stage_runs = db.relationship('StageRun', backref='stage', lazy='dynamic')


class StageRun(db.Model):
    __tablename__ = 'stage_runs'
    id = db.Column(db.Integer, primary_key=True)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=False)
    pipeline_run_id = db.Column(db.Integer, db.ForeignKey('pipeline_runs.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, running, success, failed
    started_at = db.Column(db.DateTime)
    finished_at = db.Column(db.DateTime)
    records_processed = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)


class Alert(db.Model):
    __tablename__ = 'alerts'
    id = db.Column(db.Integer, primary_key=True)
    pipeline_id = db.Column(db.Integer, db.ForeignKey('pipelines.id'), nullable=False)
    severity = db.Column(db.String(20), default='info')  # info, warning, critical
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged = db.Column(db.Boolean, default=False)
