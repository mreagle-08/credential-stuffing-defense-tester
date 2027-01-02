document.addEventListener('DOMContentLoaded', () => {
  const trendDataByRange = {
    '1h': {
      labels: ['10m', '20m', '30m', '40m', '50m', '60m'],
      vulnerable: [42, 58, 51, 72, 65, 80],
      hardened: [18, 22, 19, 28, 24, 30],
    },
    '24h': {
      labels: ['00h', '04h', '08h', '12h', '16h', '20h'],
      vulnerable: [90, 110, 150, 180, 140, 165],
      hardened: [35, 42, 55, 68, 49, 60],
    },
    '7d': {
      labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
      vulnerable: [120, 145, 132, 178, 160, 210, 195],
      hardened: [65, 82, 74, 96, 88, 116, 102],
    },
    '30d': {
      labels: ['Wk 1', 'Wk 2', 'Wk 3', 'Wk 4'],
      vulnerable: [520, 610, 580, 690],
      hardened: [210, 245, 228, 284],
    },
  };

  // Shared dark-theme Chart.js defaults
  Chart.defaults.color = '#94A3B8';
  Chart.defaults.font.family = "'Inter', sans-serif";

  // 1. Before/After Line Chart
  const trendCtx = document.getElementById('trendChart').getContext('2d');
  const trendChart = new Chart(trendCtx, {
    type: 'line',
    data: {
      labels: trendDataByRange['7d'].labels,
      datasets: [
        {
          label: 'Vulnerable (Before)',
          data: trendDataByRange['7d'].vulnerable,
          borderColor: '#F59E0B',
          backgroundColor: 'rgba(245, 158, 11, 0.12)',
          tension: 0.35,
          fill: true,
          borderWidth: 2.5,
        },
        {
          label: 'Hardened (After)',
          data: trendDataByRange['7d'].hardened,
          borderColor: '#2563EB',
          backgroundColor: 'rgba(37, 99, 235, 0.12)',
          tension: 0.35,
          fill: true,
          borderWidth: 2.5,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'top', align: 'start' },
      },
      scales: {
        x: { grid: { color: 'rgba(30, 41, 59, 0.5)' } },
        y: { grid: { color: 'rgba(30, 41, 59, 0.5)' }, beginAtZero: true },
      },
    },
  });

  // 2. Environment Comparison Bar Chart
  const barCtx = document.getElementById('comparisonBarChart').getContext('2d');
  new Chart(barCtx, {
    type: 'bar',
    data: {
      labels: ['Allowed', 'Blocked'],
      datasets: [
        {
          label: 'Vulnerable',
          data: [208, 42],
          backgroundColor: '#F59E0B',
          borderRadius: 6,
        },
        {
          label: 'Hardened',
          data: [284, 116],
          backgroundColor: '#2563EB',
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'top', align: 'start' },
      },
      scales: {
        x: { grid: { display: false } },
        y: { grid: { color: 'rgba(30, 41, 59, 0.5)' }, beginAtZero: true },
      },
    },
  });

  // Timeframe switcher
  const rangeButtons = document.querySelectorAll('#rangeSwitch button');
  rangeButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      rangeButtons.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      const range = btn.getAttribute('data-range');
      const set = trendDataByRange[range];
      trendChart.data.labels = set.labels;
      trendChart.data.datasets[0].data = set.vulnerable;
      trendChart.data.datasets[1].data = set.hardened;
      trendChart.update();
    });
  });
});