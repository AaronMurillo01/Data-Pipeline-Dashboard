document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.ack-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const url = this.action;
            const btn = this.querySelector('button');
            btn.style.opacity = '0.6';

            fetch(url, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            }).then(r => r.json()).then(data => {
                if (data.status === 'ok') {
                    const item = this.closest('.alert-item');
                    item.style.transition = 'all 0.3s ease';
                    item.style.opacity = '0.4';
                    item.classList.add('alert-item--acknowledged');
                    setTimeout(() => this.remove(), 200);
                    showToast('Alert acknowledged', 'info');
                }
            });
        });
    });

    const source = new EventSource('/stream');
    const seenAlerts = new Set();

    source.onmessage = function(event) {
        const data = JSON.parse(event.data);
        data.alerts.forEach(alert => {
            if (!seenAlerts.has(alert.id)) {
                seenAlerts.add(alert.id);
                if (typeof showToast === 'function') {
                    showToast(alert.message, alert.severity);
                }
            }
        });
    };

    source.onerror = function() {
        source.close();
        setTimeout(() => {
            const newSource = new EventSource('/stream');
            newSource.onmessage = source.onmessage;
        }, 5000);
    };
});
