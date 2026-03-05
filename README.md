# Pipeline Control

A full-stack data pipeline monitoring dashboard built with Flask. It simulates real ETL/ELT pipelines running on schedules, tracks their success and failure rates, visualizes run history with charts, and pushes live updates to the browser using Server-Sent Events.

I built this because I wanted a hands-on project that covers backend scheduling, real-time data streaming, and a clean frontend all in one app. It's not connected to any real data infrastructure. Everything is simulated, but the architecture is the same as what you'd see in a production observability tool.

**Built by Aaron Murillo**

![Dashboard](img-readme/Screenshot%202026-03-05%20151427.jpg)

## What It Does

The app ships with 6 pre-configured pipelines (User Analytics ETL, Payment Processing, Inventory Sync, Customer 360 Builder, Log Aggregation, ML Feature Store Refresh). Each pipeline has 4 stages: Extract, Transform, Load, and Validate. A background scheduler runs simulated pipeline executions every 60 seconds, randomly generating successes and failures based on configurable failure rates. When a pipeline fails, an alert gets created and pushed to the browser in real time.

The dashboard shows 4 KPI cards at the top for a quick read on total pipelines, 24-hour success rate, average duration, and active alerts. Below that is the pipeline table with inline sparkline charts showing success rate trends over time. Everything updates live without refreshing the page.

![Pipeline Detail](img-readme/Screenshot%202026-03-05%20151726.jpg)

Clicking into any pipeline shows the detail view. At the top you get stats like total runs, failure rate, avg duration, and total records processed. Below that is a visual stage flow diagram showing the Extract, Transform, Load, and Validate stages with their last run status. Two Chart.js charts show run duration over time and records processed per run. At the bottom is a timeline of recent runs that you can expand to see per-stage breakdowns and error messages.

## Alerts

![Alerts Page](img-readme/Screenshot%202026-03-05%20151557.jpg)

The alerts page lists every failure and warning across all pipelines. Each alert card has a colored severity dot on the left (red for critical, orange for warning, blue for info) and shows the failure message, timestamp, and pipeline name. You can filter by severity using the pill buttons at the top, or hit "Acknowledge All" to clear them out. Individual alerts have an "Ack" button that marks them as acknowledged with a smooth fade transition. New alerts pop in as toast notifications in the bottom right corner as they happen.

## Settings

![Settings - Controls and Failure Rates](img-readme/Screenshot%202026-03-05%20151624.jpg)

The settings page has three sections. Pipeline Controls lets you toggle individual pipelines on and off with a switch. Failure Rate Simulation has a slider for each pipeline so you can crank up or dial back how often runs fail. This is useful for testing the alerting system or seeing how the dashboard handles degraded pipelines.

![Settings - Data Export](img-readme/Screenshot%202026-03-05%20151650.jpg)

The Data Export section lets you download run history for any pipeline as a CSV file. Handy if you want to pull the data into a spreadsheet or do your own analysis.

## Tech Stack

- **Backend**: Flask, Flask-SQLAlchemy (SQLite), Flask-Login, APScheduler
- **Frontend**: Vanilla HTML/CSS/JS, Chart.js, Lucide Icons
- **Fonts**: Plus Jakarta Sans, Inter, JetBrains Mono
- **Real-time**: Server-Sent Events (SSE) for live dashboard updates

## Project Structure

```
app/
  blueprints/
    dashboard.py    # Main dashboard view and SSE stream
    pipelines.py    # Pipeline detail page
    alerts.py       # Alerts list, filtering, acknowledgement
    settings.py     # Pipeline toggles, failure rate config
    api.py          # JSON health endpoint
    auth.py         # Login/logout
    export.py       # CSV export
  static/
    css/style.css   # All styles
    js/
      dashboard.js  # KPI counters, SSE client, search filter
      pipeline.js   # Chart.js config, flow diagram animations
      alerts.js     # Alert acknowledgement, live alert toasts
  templates/
    base.html       # Top nav layout, toast system, keyboard shortcuts
    dashboard.html  # KPI cards, pipeline table with sparklines
    pipeline_detail.html  # Stats, flow diagram, charts, run timeline
    alerts.html     # Alert list with severity filters
    settings.html   # Toggles, sliders, export buttons
    login.html      # Login form
  models.py         # SQLAlchemy models (Pipeline, PipelineRun, Stage, StageRun, Alert)
  seed.py           # Generates 30 days of historical run data on first boot
  scheduler.py      # APScheduler job that simulates pipeline runs
  config.py         # App configuration
run.py              # Entry point
```

## Getting Started

```bash
# Clone the repo
git clone https://github.com/yourusername/Data-Pipeline-Dashboard.git
cd Data-Pipeline-Dashboard

# Install dependencies
pip install -r requirements.txt

# Run it
python run.py
```

Open `http://127.0.0.1:5000` in your browser. Login with `admin` / `admin`.

On first run, the app seeds the database with 6 pipelines and about 30 days of simulated run history. The scheduler starts automatically and generates new runs every 60 seconds.

## Features

- Live-updating KPI cards and pipeline table via Server-Sent Events
- Inline sparkline area charts in the pipeline table
- Per-pipeline detail view with stage flow diagram, duration/records charts, and expandable run history
- Alert system with severity filtering, individual/bulk acknowledgement, and toast notifications
- Configurable failure rates per pipeline via settings sliders
- CSV export for any pipeline's run history
- Client-side pipeline search/filter
- Keyboard shortcuts (D for Dashboard, A for Alerts, S for Settings)
- Responsive layout that works on smaller screens

## Default Login

Username: `admin`
Password: `admin`
