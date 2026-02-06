/**
 * Simple Chart.js wrapper for Cafe Platform
 * Chart.js v4.4.0
 */

// Chart.js implementation (simplified version)
class Chart {
    constructor(ctx, config) {
        this.ctx = ctx;
        this.config = config;
        this.canvas = ctx.canvas;
        this.render();
    }

    render() {
        // Simple chart rendering - in production use Chart.js library
        const { data, options } = this.config;

        if (this.config.type === 'line') {
            this.renderLineChart(data, options);
        } else if (this.config.type === 'bar') {
            this.renderBarChart(data, options);
        } else if (this.config.type === 'doughnut') {
            this.renderDoughnutChart(data, options);
        }
    }

    renderLineChart(data, options) {
        const ctx = this.ctx;
        const canvas = this.canvas;
        const width = canvas.width;
        const height = canvas.height;

        // Clear canvas
        ctx.clearRect(0, 0, width, height);

        // Chart dimensions
        const padding = 60;
        const chartWidth = width - padding * 2;
        const chartHeight = height - padding * 2;

        // Data processing
        const datasets = data.datasets || [];
        const labels = data.labels || [];

        if (!datasets.length || !labels.length) return;

        // Calculate scales
        const allValues = datasets.flatMap(ds => ds.data);
        const minValue = Math.min(...allValues);
        const maxValue = Math.max(...allValues);
        const valueRange = maxValue - minValue || 1;

        // Draw grid
        ctx.strokeStyle = '#e9ecef';
        ctx.lineWidth = 1;

        // Vertical grid lines
        for (let i = 0; i <= labels.length; i++) {
            const x = padding + (i * chartWidth) / labels.length;
            ctx.beginPath();
            ctx.moveTo(x, padding);
            ctx.lineTo(x, height - padding);
            ctx.stroke();
        }

        // Horizontal grid lines
        for (let i = 0; i <= 5; i++) {
            const y = padding + (i * chartHeight) / 5;
            ctx.beginPath();
            ctx.moveTo(padding, y);
            ctx.lineTo(width - padding, y);
            ctx.stroke();
        }

        // Draw datasets
        datasets.forEach((dataset, datasetIndex) => {
            ctx.strokeStyle = dataset.borderColor || '#007bff';
            ctx.lineWidth = 2;
            ctx.beginPath();

            dataset.data.forEach((value, index) => {
                const x = padding + (index * chartWidth) / (labels.length - 1);
                const y = padding + chartHeight - ((value - minValue) * chartHeight) / valueRange;

                if (index === 0) {
                    ctx.moveTo(x, y);
                } else {
                    ctx.lineTo(x, y);
                }
            });

            ctx.stroke();

            // Draw points
            ctx.fillStyle = dataset.backgroundColor || dataset.borderColor || '#007bff';
            dataset.data.forEach((value, index) => {
                const x = padding + (index * chartWidth) / (labels.length - 1);
                const y = padding + chartHeight - ((value - minValue) * chartHeight) / valueRange;

                ctx.beginPath();
                ctx.arc(x, y, 4, 0, 2 * Math.PI);
                ctx.fill();
            });
        });

        // Draw axes labels
        ctx.fillStyle = '#6c757d';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';

        // X-axis labels
        labels.forEach((label, index) => {
            const x = padding + (index * chartWidth) / (labels.length - 1);
            ctx.fillText(label, x, height - 20);
        });

        // Y-axis labels
        for (let i = 0; i <= 5; i++) {
            const value = minValue + (valueRange * i) / 5;
            const y = padding + chartHeight - (i * chartHeight) / 5;
            ctx.textAlign = 'right';
            ctx.fillText(Math.round(value), padding - 10, y + 4);
        }
    }

    renderBarChart(data, options) {
        // Simplified bar chart implementation
        const ctx = this.ctx;
        const canvas = this.canvas;
        const width = canvas.width;
        const height = canvas.height;

        ctx.clearRect(0, 0, width, height);

        const datasets = data.datasets || [];
        const labels = data.labels || [];

        if (!datasets.length || !labels.length) return;

        const padding = 60;
        const chartWidth = width - padding * 2;
        const chartHeight = height - padding * 2;

        const allValues = datasets.flatMap(ds => ds.data);
        const maxValue = Math.max(...allValues) || 1;

        const barWidth = chartWidth / (labels.length * datasets.length);
        const groupWidth = chartWidth / labels.length;

        datasets.forEach((dataset, datasetIndex) => {
            ctx.fillStyle = dataset.backgroundColor || '#007bff';

            dataset.data.forEach((value, index) => {
                const groupX = padding + (index * groupWidth);
                const barX = groupX + (datasetIndex * barWidth) + 5;
                const barHeight = (value * chartHeight) / maxValue;
                const barY = padding + chartHeight - barHeight;

                ctx.fillRect(barX, barY, barWidth - 10, barHeight);
            });
        });
    }

    renderDoughnutChart(data, options) {
        // Simplified doughnut chart implementation
        const ctx = this.ctx;
        const canvas = this.canvas;
        const width = canvas.width;
        const height = canvas.height;
        const centerX = width / 2;
        const centerY = height / 2;
        const radius = Math.min(width, height) / 3;

        ctx.clearRect(0, 0, width, height);

        const datasets = data.datasets || [];
        if (!datasets.length) return;

        const dataset = datasets[0];
        const total = dataset.data.reduce((sum, value) => sum + value, 0);
        let startAngle = 0;

        dataset.data.forEach((value, index) => {
            const sliceAngle = (value / total) * 2 * Math.PI;

            ctx.fillStyle = dataset.backgroundColor[index] || '#007bff';
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.arc(centerX, centerY, radius, startAngle, startAngle + sliceAngle);
            ctx.closePath();
            ctx.fill();

            startAngle += sliceAngle;
        });

        // Inner circle for doughnut effect
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius * 0.6, 0, 2 * Math.PI);
        ctx.fill();
    }

    destroy() {
        // Cleanup
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }
}

// Make Chart available globally
window.Chart = Chart;