/**
 * Chart utilities for the Candle Tracker dashboard.
 */

/**
 * Create a trend line chart for score history.
 * @param {string} canvasId - ID of the canvas element
 * @param {Array} labels - Array of date labels
 * @param {Array} data - Array of score values
 * @param {string} label - Dataset label
 * @param {string} color - Line color (optional)
 */
function createScoreChart(canvasId, labels, data, label = 'Score', color = '#8B4513') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx.getContext('2d'), {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                borderColor: color,
                backgroundColor: hexToRgba(color, 0.1),
                fill: true,
                tension: 0.3,
                pointRadius: 3,
                pointHoverRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: {
                        color: 'rgba(0,0,0,0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

/**
 * Create a multi-line comparison chart.
 * @param {string} canvasId - ID of the canvas element
 * @param {Array} labels - Array of date labels
 * @param {Array} datasets - Array of dataset objects with name, data, and optional color
 */
function createComparisonChart(canvasId, labels, datasets) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const colors = ['#8B4513', '#D2691E', '#F4A460', '#DEB887', '#BC8F8F'];

    const chartDatasets = datasets.map((ds, index) => ({
        label: ds.name,
        data: ds.data,
        borderColor: ds.color || colors[index % colors.length],
        backgroundColor: 'transparent',
        tension: 0.3,
        pointRadius: 2,
        pointHoverRadius: 4
    }));

    return new Chart(ctx.getContext('2d'), {
        type: 'line',
        data: {
            labels: labels,
            datasets: chartDatasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

/**
 * Create a sentiment gauge chart.
 * @param {string} canvasId - ID of the canvas element
 * @param {number} value - Sentiment value (-1 to 1)
 */
function createSentimentGauge(canvasId, value) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    // Normalize value from -1..1 to 0..100
    const normalized = (value + 1) * 50;

    // Determine color based on sentiment
    let color;
    if (value > 0.3) {
        color = '#28a745'; // Green for positive
    } else if (value < -0.3) {
        color = '#dc3545'; // Red for negative
    } else {
        color = '#6c757d'; // Gray for neutral
    }

    return new Chart(ctx.getContext('2d'), {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [normalized, 100 - normalized],
                backgroundColor: [color, '#e9ecef'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            circumference: 180,
            rotation: 270,
            cutout: '75%',
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            }
        }
    });
}

/**
 * Create a bar chart for mention/engagement comparison.
 * @param {string} canvasId - ID of the canvas element
 * @param {Array} labels - Entity names
 * @param {Array} mentions - Mention counts
 * @param {Array} engagement - Engagement totals
 */
function createMentionEngagementChart(canvasId, labels, mentions, engagement) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx.getContext('2d'), {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Mentions',
                    data: mentions,
                    backgroundColor: '#8B4513',
                    borderRadius: 4
                },
                {
                    label: 'Engagement',
                    data: engagement,
                    backgroundColor: '#D2691E',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

/**
 * Convert hex color to rgba.
 * @param {string} hex - Hex color code
 * @param {number} alpha - Alpha value (0-1)
 * @returns {string} RGBA color string
 */
function hexToRgba(hex, alpha) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

/**
 * Fetch score history from API and create chart.
 * @param {string} canvasId - ID of the canvas element
 * @param {string} entityType - 'house' or 'fragrance'
 * @param {number} entityId - Entity ID
 */
async function loadScoreHistoryChart(canvasId, entityType, entityId) {
    try {
        const response = await fetch(`/api/scores/history/${entityType}/${entityId}`);
        const data = await response.json();

        if (data.length === 0) {
            return null;
        }

        const labels = data.map(d => {
            const date = new Date(d.date);
            return `${date.getMonth() + 1}/${date.getDate()}`;
        });
        const scores = data.map(d => d.composite_score || 0);

        return createScoreChart(canvasId, labels, scores);
    } catch (error) {
        console.error('Error loading score history:', error);
        return null;
    }
}
