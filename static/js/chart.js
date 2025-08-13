// Chart.js theme configuration
Chart.defaults.color = '#6b7280';
Chart.defaults.borderColor = '#e5e7eb';
Chart.defaults.backgroundColor = 'rgba(102, 126, 234, 0.1)';

// Global variables for table data
let allTableData = [];
let displayedRows = 0;
const ROWS_PER_PAGE = 10;

async function fetchJSON(url) {
  try {
    const response = await fetch(url);
    if (!response.ok)
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    return await response.json();
  } catch (error) {
    console.error(`Failed to fetch ${url}:`, error);
    throw error;
  }
}

function createChart(elementId, config) {
  const ctx = document.getElementById(elementId);
  return new Chart(ctx, {
    ...config,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            usePointStyle: true,
            padding: 20,
            font: { size: 12, weight: '500' },
            color: '#374151',
          },
        },
        tooltip: {
          backgroundColor: 'rgba(31, 41, 55, 0.95)',
          titleColor: '#ffffff',
          bodyColor: '#d1d5db',
          borderColor: '#e5e7eb',
          borderWidth: 1,
          cornerRadius: 12,
          displayColors: true,
          padding: 12,
        },
      },
      scales:
        config.type !== 'pie' && config.type !== 'doughnut'
          ? {
              x: {
                grid: { color: '#f3f4f6', drawBorder: false },
                ticks: { font: { size: 11 }, color: '#6b7280' },
              },
              y: {
                grid: { color: '#f3f4f6', drawBorder: false },
                ticks: { font: { size: 11 }, color: '#6b7280' },
              },
            }
          : {},
      animation: {
        duration: 1500,
        easing: 'easeOutQuart',
      },
      ...config.options,
    },
  });
}

// Color scheme
const colors = {
  primary: '#667eea',
  blue: '#3b82f6',
  green: '#10b981',
  red: '#ef4444',
  orange: '#f59e0b',
  purple: '#8b5cf6',
  indigo: '#6366f1',
};

// Monthly Sales Chart
fetchJSON('/api/monthly-sales/')
  .then(({ labels, values }) => {
    createChart('monthlySales', {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Total Sales ($)',
            data: values,
            borderColor: colors.primary,
            backgroundColor: 'rgba(102, 126, 234, 0.1)',
            borderWidth: 3,
            fill: true,
            tension: 0.4,
            pointBackgroundColor: colors.primary,
            pointBorderColor: '#ffffff',
            pointBorderWidth: 2,
            pointRadius: 6,
            pointHoverRadius: 8,
          },
        ],
      },
    });
  })
  .catch((error) => {
    document.getElementById('monthlySales').parentElement.innerHTML =
      '<div class="flex items-center justify-center h-80 text-red-500 bg-red-50 rounded-xl border border-red-200"><span class="text-center">Failed to load monthly sales data</span></div>';
  });

// Top Customers Chart
fetchJSON('/api/top-customers/')
  .then(({ labels, values }) => {
    createChart('topCustomers', {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Total Purchase ($)',
            data: values,
            backgroundColor: [
              colors.blue,
              colors.green,
              colors.orange,
              colors.purple,
              colors.indigo,
            ],
            borderRadius: 8,
            borderSkipped: false,
          },
        ],
      },
    });
  })
  .catch((error) => {
    document.getElementById('topCustomers').parentElement.innerHTML =
      '<div class="flex items-center justify-center h-80 text-red-500 bg-red-50 rounded-xl border border-red-200"><span class="text-center">Failed to load customer data</span></div>';
  });

// Sales by Category Chart
fetchJSON('/api/sales-by-category/')
  .then(({ labels, values }) => {
    createChart('salesByCategory', {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Total Sales ($)',
            data: values,
            backgroundColor: colors.primary,
            borderRadius: 12,
            borderSkipped: false,
          },
        ],
      },
    });
  })
  .catch((error) => {
    document.getElementById('salesByCategory').parentElement.innerHTML =
      '<div class="flex items-center justify-center h-80 text-red-500 bg-red-50 rounded-xl border border-red-200"><span class="text-center">Failed to load category data</span></div>';
  });

// Low Stock Alerts Chart
fetchJSON('/api/low-stock-alert/')
  .then(({ labels, values, threshold }) => {
    createChart('lowStockAlerts', {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Current Stock',
            data: values,
            backgroundColor: values.map((value) =>
              value < threshold * 0.3
                ? colors.red
                : value < threshold * 0.6
                ? colors.orange
                : colors.green
            ),
            borderRadius: 8,
            borderSkipped: false,
          },
        ],
      },
      options: {
        plugins: {
          annotation: {
            annotations: [
              {
                type: 'line',
                mode: 'horizontal',
                scaleID: 'y',
                value: threshold - 0.5, // Position just below the threshold
                borderColor: colors.red,
                borderWidth: 2,
                borderDash: [6, 6],
                label: {
                  content: 'Low Stock Threshold',
                  enabled: true,
                  position: 'right',
                  backgroundColor: 'rgba(0,0,0,0.7)',
                  color: '#fff',
                  font: {
                    size: 10,
                  },
                },
              },
            ],
          },
        },
      },
    });
  })
  .catch((error) => {
    console.log(error);
    document.getElementById('lowStockAlerts').parentElement.innerHTML =
      '<div class="flex items-center justify-center h-80 text-red-500 bg-red-50 rounded-xl border border-red-200"><span class="text-center">Failed to load stock alert data</span></div>';
  });

// Individual Category Trends - Small Multiples
fetchJSON('/api/category-trends/')
  .then((data) => {
    const container = document.getElementById('categoryTrendsContainer');
    container.innerHTML = ''; // Clear any existing content

    const colors = [
      '#6366f1',
      '#8b5cf6',
      '#ec4899', // Purples/pinks
      '#3b82f6',
      '#0ea5e9',
      '#06b6d4', // Blues
      '#10b981',
      '#84cc16',
      '#f59e0b', // Greens/yellows
      '#f97316',
      '#ef4444',
      '#64748b', // Oranges/reds/grays
    ];

    Object.keys(data).forEach((category, index) => {
      const chartId = `categoryTrend-${index}`;
      const color = colors[index % colors.length];

      // Create chart container
      const chartContainer = document.createElement('div');
      chartContainer.className =
        'bg-gray-50 p-4 rounded-lg border border-gray-200';
      chartContainer.innerHTML = `
                <h3 class="text-sm font-semibold text-gray-700 mb-2">${category}</h3>
                <div class="relative h-48">
                    <canvas id="${chartId}"></canvas>
                </div>
            `;
      container.appendChild(chartContainer);

      // Create chart
      new Chart(document.getElementById(chartId), {
        type: 'line',
        data: {
          labels: data[category].labels,
          datasets: [
            {
              label: 'Sales',
              data: data[category].data,
              borderColor: color,
              backgroundColor: `${color}20`,
              borderWidth: 2,
              tension: 0.4,
              fill: true,
              pointRadius: 0,
              pointHoverRadius: 3,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: function (context) {
                  return '$' + context.raw.toLocaleString();
                },
              },
            },
          },
          scales: {
            x: {
              display: false,
              grid: { display: false },
            },
            y: {
              display: true,
              grid: { display: true, color: '#f3f4f6' },
              ticks: {
                callback: function (value) {
                  return '$' + value.toLocaleString();
                },
                maxTicksLimit: 5,
              },
            },
          },
          interaction: {
            intersect: false,
            mode: 'index',
          },
        },
      });
    });
  })
  .catch((error) => {
    document.getElementById('categoryTrendsContainer').innerHTML =
      '<div class="flex items-center justify-center h-48 text-red-500 bg-red-50 rounded-xl border border-red-200 col-span-4"><span class="text-center">Failed to load individual category trends data</span></div>';
  });

// Add CSS animation
const style = document.createElement('style');
style.textContent = `
            @keyframes fadeIn {
                from {
                    opacity: 0;
                    transform: translateY(10px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
        `;
document.head.appendChild(style);
