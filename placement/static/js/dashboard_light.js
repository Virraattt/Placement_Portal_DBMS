// Department Analytics Chart
const deptCtx = document.getElementById('deptChart').getContext('2d');
new Chart(deptCtx, {
    type: 'bar',
    data: {
        labels: ['CSE', 'ECE', 'EEE', 'MECH', 'CIVIL'],
        datasets: [{
            label: 'Students Placed',
            data: [85, 72, 68, 54, 42],
            backgroundColor: '#4f6ef7',
            borderRadius: 6,
            barThickness: 40
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                grid: {
                    color: '#f0f0f0'
                },
                ticks: {
                    color: '#888'
                }
            },
            x: {
                grid: {
                    display: false
                },
                ticks: {
                    color: '#666'
                }
            }
        }
    }
});

// Total Students Donut Chart
const totalCtx = document.getElementById('totalStudentsChart').getContext('2d');
new Chart(totalCtx, {
    type: 'doughnut',
    data: {
        datasets: [{
            data: [70, 30],
            backgroundColor: ['#4f6ef7', '#dbe4ff'],
            borderWidth: 0,
            hoverOffset: 4
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '75%',
        plugins: {
            legend: {
                display: false
            },
            tooltip: {
                enabled: true
            }
        }
    }
});

// Add text in the center of donut
const totalStudentsChart = Chart.getChart('totalStudentsChart');
if (totalStudentsChart) {
    const originalDraw = totalStudentsChart.draw;
    totalStudentsChart.draw = function () {
        originalDraw.apply(this, arguments);

        const ctx = this.ctx;
        const centerX = this.width / 2;
        const centerY = this.height / 2;

        ctx.save();
        ctx.font = 'bold 24px Inter';
        ctx.fillStyle = '#4f6ef7';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('326', centerX, centerY);
        ctx.restore();
    };
}
