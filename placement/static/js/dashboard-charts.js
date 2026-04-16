document.addEventListener('DOMContentLoaded', function () {
    // Premium dashboard chart theme
    Chart.defaults.color = '#888888';
    Chart.defaults.font.family = "'Inter', sans-serif";

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            }
        }
    };

    const commonScales = {
        x: {
            grid: { display: false, drawBorder: false },
            ticks: { color: '#888888', font: { size: 11 } }
        },
        y: {
            grid: {
                color: 'rgba(255, 255, 255, 0.05)',
                drawBorder: false
            },
            ticks: { color: '#888888', font: { size: 11 }, maxTicksLimit: 5 }
        }
    };

    // Student Chart - Line chart (neon green)
    Promise.resolve([
        { label: 'Jan', value: 65 },
        { label: 'Feb', value: 72 },
        { label: 'Mar', value: 68 },
        { label: 'Apr', value: 78 },
        { label: 'May', value: 75 }
    ]).then(data => {
        const ctx = document.getElementById('studentChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.map(d => d.label),
                    datasets: [{
                        label: 'Placements',
                        data: data.map(d => d.value),
                        borderColor: '#A3FF12',
                        backgroundColor: 'rgba(163, 255, 18, 0.1)',
                        borderWidth: 2.5,
                        tension: 0.5,
                        pointRadius: 4,
                        pointBackgroundColor: '#0b0b0b',
                        pointBorderColor: '#A3FF12',
                        pointBorderWidth: 2,
                        fill: true
                    }]
                },
                options: {
                    ...chartOptions,
                    scales: {
                        x: { ...commonScales.x, display: true },
                        y: { ...commonScales.y, display: true }
                    }
                }
            });
        }
    });

    // Company Chart - Bar chart (orange)
    Promise.resolve([
        { label: 'Q1', value: 45 },
        { label: 'Q2', value: 52 },
        { label: 'Q3', value: 48 },
        { label: 'Q4', value: 61 },
        { label: 'Q1', value: 55 }
    ]).then(data => {
        const ctx = document.getElementById('companyChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.map(d => d.label),
                    datasets: [{
                        label: 'Companies',
                        data: data.map(d => d.value),
                        backgroundColor: '#FF9F1C',
                        borderRadius: 8,
                        barThickness: 20
                    }]
                },
                options: {
                    ...chartOptions,
                    scales: {
                        x: { ...commonScales.x, display: true },
                        y: { ...commonScales.y, display: true }
                    }
                }
            });
        }
    });

    // Department Chart - Larger bar chart
    Promise.resolve([
        { label: 'Computer Science', value: 320 },
        { label: 'Electronics', value: 280 },
        { label: 'Mechanical', value: 250 },
        { label: 'Civil', value: 180 },
        { label: 'Electrical', value: 210 }
    ]).then(data => {
        const ctx = document.getElementById('deptChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.map(d => d.label),
                    datasets: [{
                        label: 'Students',
                        data: data.map(d => d.value),
                        backgroundColor: '#A3FF12',
                        borderRadius: 8,
                        barThickness: 25
                    }]
                },
                options: {
                    ...chartOptions,
                    scales: {
                        x: { ...commonScales.x, display: true },
                        y: { ...commonScales.y, display: true }
                    }
                }
            });
        }
    });

    // Success Chart - Pie/Doughnut
    Promise.resolve([65, 35]).then(data => {
        const ctx = document.getElementById('successChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: ['Placed', 'Unplaced'],
                    datasets: [{
                        data: data,
                        backgroundColor: ['#A3FF12', 'rgba(255, 255, 255, 0.1)'],
                        borderColor: '#0b0b0b',
                        borderWidth: 2
                    }]
                },
                options: {
                    ...chartOptions,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'bottom',
                            labels: {
                                color: '#888888',
                                padding: 15,
                                font: { size: 11 }
                            }
                        }
                    }
                }
            });
        }
    });

    // Skills Chart - Horizontal bar
    Promise.resolve([
        { label: 'Python', value: 85 },
        { label: 'Java', value: 72 },
        { label: 'JavaScript', value: 68 },
        { label: 'SQL', value: 80 },
        { label: '.NET', value: 55 }
    ]).then(data => {
        const ctx = document.getElementById('skillsChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.map(d => d.label),
                    datasets: [{
                        label: 'Demand',
                        data: data.map(d => d.value),
                        backgroundColor: '#FF9F1C',
                        borderRadius: 8,
                        barThickness: 18
                    }]
                },
                options: {
                    indexAxis: 'y',
                    ...chartOptions,
                    scales: {
                        x: { ...commonScales.x, display: true, max: 100 },
                        y: { ...commonScales.y, display: true }
                    }
                }
            });
        }
    });
});
