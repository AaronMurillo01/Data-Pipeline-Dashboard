document.addEventListener('DOMContentLoaded', () => {
    // Animated counters with smooth easing
    const counters = document.querySelectorAll('[data-counter]');
    counters.forEach(el => {
        const target = parseFloat(el.dataset.counter);
        const decimals = parseInt(el.dataset.decimals || '0');
        const unit = el.querySelector('.kpi-unit');
        const unitText = unit ? unit.textContent : '';
        const duration = 1000;
        const startTime = performance.now();

        function easeOutExpo(t) {
            return t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
        }

        function update(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = easeOutExpo(progress);
            const current = (target * eased).toFixed(decimals);

            if (unit) {
                el.innerHTML = current + `<span class="kpi-unit">${unitText}</span>`;
            } else {
                el.textContent = Math.round(target * eased);
            }

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    });

    // Pipeline search filter
    const searchInput = document.getElementById('pipeline-search');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const rows = document.querySelectorAll('#pipeline-tbody tr');
            rows.forEach(row => {
                const name = row.querySelector('.pipeline-name')?.textContent.toLowerCase() || '';
                row.style.display = name.includes(query) ? '' : 'none';
            });
        });
    }

    connectSSE();
});

let lastAlertIds = new Set();

function connectSSE() {
    const source = new EventSource('/stream');

    source.onmessage = function(event) {
        const data = JSON.parse(event.data);

        animateKPIUpdate('kpi-pipelines', data.kpi.total_pipelines, 0);
        animateKPIUpdate('kpi-success', data.kpi.success_rate, 1, '%');
        animateKPIUpdate('kpi-duration', data.kpi.avg_duration, 1, 's');
        animateKPIUpdate('kpi-alerts', data.kpi.active_alerts, 0);

        data.pipelines.forEach(p => {
            const row = document.querySelector(`tr[data-pipeline-id="${p.id}"]`);
            if (!row) return;

            const statusCell = row.cells[2];
            const statusClass = p.last_status === 'success' ? 'healthy' :
                               (p.last_status === 'failed' ? 'failed' : 'running');
            const pulseClass = p.last_status === 'running' ? 'pulse' : '';
            const label = p.last_status.charAt(0).toUpperCase() + p.last_status.slice(1);
            statusCell.innerHTML = `
                <span class="status-badge status-badge--${p.last_status}">
                    <span class="status-dot status-dot--${statusClass} ${pulseClass}"></span>
                    ${label}
                </span>
            `;

            if (p.last_run_time) {
                const d = new Date(p.last_run_time + 'Z');
                const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
                const formatted = `${months[d.getMonth()]} ${String(d.getDate()).padStart(2,'0')}, ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`;
                row.cells[3].innerHTML = `<span class="pipeline-time">${formatted}</span>`;
            }

            const rateClass = p.success_rate >= 90 ? 'high' : (p.success_rate >= 70 ? 'mid' : 'low');
            const rateEl = row.cells[4].querySelector('.sparkline-value');
            if (rateEl) {
                rateEl.className = `sparkline-value sparkline-value--${rateClass}`;
                rateEl.textContent = p.success_rate + '%';
            }
        });

        data.alerts.forEach(alert => {
            if (!lastAlertIds.has(alert.id)) {
                lastAlertIds.add(alert.id);
                if (typeof showToast === 'function') {
                    showToast(alert.message, alert.severity);
                }
            }
        });
    };

    source.onerror = function() {
        source.close();
        setTimeout(connectSSE, 5000);
    };
}

function animateKPIUpdate(id, newValue, decimals, unit) {
    const el = document.getElementById(id);
    if (!el) return;

    const currentText = el.textContent.replace(/[^0-9.\-]/g, '');
    const current = parseFloat(currentText) || 0;
    const target = parseFloat(newValue);

    if (Math.abs(current - target) < 0.01) return;

    const duration = 500;
    const startTime = performance.now();

    function easeOutExpo(t) {
        return t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
    }

    function update(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easeOutExpo(progress);
        const value = current + (target - current) * eased;
        const formatted = decimals > 0 ? value.toFixed(decimals) : Math.round(value);

        if (unit) {
            el.innerHTML = formatted + `<span class="kpi-unit">${unit}</span>`;
        } else {
            el.textContent = formatted;
        }

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}
