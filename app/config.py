import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mission-control-secret-key-change-in-prod')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, '..', 'pipeline.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SCHEDULER_ENABLED = True
    SIMULATION_INTERVAL_SECONDS = 60
    DEFAULT_FAILURE_RATE = 0.12
