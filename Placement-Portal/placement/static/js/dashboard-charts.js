document.addEventListener('DOMContentLoaded', function() {
    // Dark theme text and grid colors
    Chart.defaults.color = '#888888';
    Chart.defaults.font.family = "'Inter', sans-serif";
    
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { 
                position: 'bottom',
                labels: { color: '#888888', usePointStyle: true, boxWidth: 6 }
            }
        },
        scales: {
            x: {
                grid: { display: false, drawBorder: false },
                ticks: { color: '#888888', font: { size: 10 } }
            },
            y: {
                grid: { 
                    color: 'rgba(255, 255, 255, 0.05)',
                    borderDash: [5, 5],
                    drawBorder: false
                },
                ticks: { color: '#888888', font: { size: 10 }, maxTicksLimit: 5 }
            }
        }
    };

    // 1. Students Per Department -> Now using for CGPA Placeholder (Line Chart)
    // Actually, in dashboard.html we have:
    // cgpaChart -> Students Overview (Line)
    // companyChart -> Company Overview (Bar/Scatter)
    // deptChart -> Department Analytics (Bar)
    
    // We will use the existing API endpoints but map them to the new canvases.

    // A) Students Overview (Line chart in first card)
    // Uses the /admin/api/charts/students-per-dept data just as placeholder, or we can just fetch cgpa and render a line
    fetch('/admin/api/charts/avg-cgpa-per-dept')
        .then(response => response.json())
        .then(data => {
            const ctx = document.getElementById('cgpaChart');
            if(ctx) {
                new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: data.map(d => d.label.substring(0, 3)),
                        datasets: [{
                            label: 'Avg CGPA',
                            data: data.map(d => d.value),
                            borderColor: '#a3e635', // neon green
                            backgroundColor: 'rgba(163, 230, 53, 0.1)',
                            borderWidth: 2,
                            tension: 0.4,
                            pointBackgroundColor: '#0e0f0f',
                            pointBorderColor: '#a3e635',
                            pointBorderWidth: 2,
                            fill: true
                        }]
                    },
                    options: {
                        ...commonOptions,
                        plugins: { legend: { display: false } },
                        scales: {
                            x: { display: false },
                            y: { display: false, min: 5 }
                        },
                        layout: { padding: 0 }
                    }
                });
            }
        });

    // B) Company Overview (Bar chart in second card)
    fetch('/admin/api/charts/placements-per-company')
        .then(response => response.json())
        .then(data => {
            const ctx = document.getElementById('companyChart');
            if(ctx) {
                new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: data.slice(0, 6).map(d => d.label.substring(0, 5)),
                        datasets: [{
                            label: 'Placements',
                            data: data.slice(0, 6).map(d => d.value),
                            backgroundColor: '#fb923c', // orange
                            borderRadius: 20,
                            barThickness: 8
                        }]
                    },
                    options: {
                        ...commonOptions, 
                        plugins: { legend: { display: false } },
                        scales: { 
                            x: { display: false },
                            y: { display: false }
                        },
                        layout: { padding: 0 }
                    }
                });
            }
        });

    // C) Department Distribution (Large Bar chart at bottom)
    fetch('/admin/api/charts/students-per-dept')
        .then(response => response.json())
        .then(data => {
            const ctx = document.getElementById('deptChart');
            if(ctx) {
                // Let's make it a horizontal bar chart or custom thick bar chart
                new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: data.map(d => d.label),
                        datasets: [{
                            label: 'Students',
                            data: data.map(d => d.value),
                            backgroundColor: '#a3e635', // neon green
                            borderRadius: 20,
                            barThickness: 24
                        }]
                    },
                    options: {
                        ...commonOptions, 
                        plugins: { legend: { display: false } },
                        scales: {
                            y: {
                                grid: { 
                                    color: 'rgba(255, 255, 255, 0.05)',
                                    drawBorder: false
                                },
                                ticks: { color: '#888888' }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: '#888888' }
                            }
                        }
                    }
                });
            }
        });
});
