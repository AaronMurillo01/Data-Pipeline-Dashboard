document.addEventListener('DOMContentLoaded', () => {
    // Chart.js defaults for light SaaS theme
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', system-ui, sans-serif";
    Chart.defaults.font.size = 11;
    Chart.defaults.font.weight = 400;

    const gridColor = '#f1f5f9';
    const tooltipStyle = {
        backgroundColor: '#1e293b',
        borderColor: 'transparent',
        borderWidth: 0,
        titleFont: { family: "'Inter', sans-serif", weight: 600, size: 12 },
        bodyFont: { family: "'Inter', sans-serif", size: 12 },
        padding: 12,
        cornerRadius: 8,
        titleColor: '#ffffff',
        bodyColor: '#cbd5e1',
        displayColors: false,
    };

    // Duration Line Chart
    const durationCtx = document.getElementById('durationChart');
    if (durationCtx && typeof durationLabels !== 'undefined') {
        const ctx = durationCtx.getContext('2d');
        const gradient = ctx.createLinearGradient(0, 0, 0, 240);
        gradient.addColorStop(0, 'rgba(79, 70, 229, 0.08)');
        gradient.addColorStop(1, 'rgba(79, 70, 229, 0)');

        new Chart(durationCtx, {
            type: 'line',
            data: {
                labels: durationLabels,
                datasets: [{
                    label: 'Duration (s)',
                    data: durationValues,
                    borderColor: '#4f46e5',
                    backgroundColor: gradient,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.35,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    pointBackgroundColor: '#4f46e5',
                    pointHoverBackgroundColor: '#4f46e5',
                    pointBorderWidth: 0,
                    pointHoverBorderWidth: 2,
                    pointHoverBorderColor: '#ffffff',
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 600, easing: 'easeOutQuart' },
                interaction: { mode: 'index', intersect: false },
                plugins: { legend: { display: false }, tooltip: tooltipStyle },
                scales: {
                    x: {
                        grid: { color: gridColor, drawBorder: false },
                        ticks: { maxRotation: 45, maxTicksLimit: 8 },
                        border: { display: false },
                    },
                    y: {
                        grid: { color: gridColor, drawBorder: false },
                        beginAtZero: true,
                        ticks: { callback: v => v + 's' },
                        border: { display: false },
                    }
                }
            }
        });
    }

    // Records Bar Chart
    const recordsCtx = document.getElementById('recordsChart');
    if (recordsCtx && typeof recordsLabels !== 'undefined') {
        new Chart(recordsCtx, {
            type: 'bar',
            data: {
                labels: recordsLabels,
                datasets: [{
                    label: 'Records',
                    data: recordsValues,
                    backgroundColor: 'rgba(79, 70, 229, 0.12)',
                    borderColor: 'rgba(79, 70, 229, 0.3)',
                    borderWidth: 1,
                    borderRadius: 6,
                    borderSkipped: false,
                    hoverBackgroundColor: 'rgba(79, 70, 229, 0.2)',
                    hoverBorderColor: '#4f46e5',
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 600, easing: 'easeOutQuart' },
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        ...tooltipStyle,
                        callbacks: { label: ctx => ctx.parsed.y.toLocaleString() + ' records' }
                    }
                },
                scales: {
                    x: {
                        grid: { color: gridColor, drawBorder: false },
                        ticks: { maxRotation: 45, maxTicksLimit: 8 },
                        border: { display: false },
                    },
                    y: {
                        grid: { color: gridColor, drawBorder: false },
                        beginAtZero: true,
                        ticks: { callback: v => v >= 1000 ? (v/1000).toFixed(0) + 'k' : v },
                        border: { display: false },
                    }
                }
            }
        });
    }

    // Animate flow nodes in sequence
    const nodes = document.querySelectorAll('.flow-node');
    nodes.forEach((node, i) => {
        node.style.opacity = '0';
        node.style.transform = 'translateY(6px)';
        setTimeout(() => {
            node.style.transition = 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)';
            node.style.opacity = '1';
            node.style.transform = 'translateY(0)';
        }, 200 + i * 100);
    });

    const connectors = document.querySelectorAll('.flow-connector');
    connectors.forEach((conn, i) => {
        conn.style.opacity = '0';
        setTimeout(() => {
            conn.style.transition = 'opacity 0.3s ease';
            conn.style.opacity = '1';
        }, 300 + i * 100);
    });
});
