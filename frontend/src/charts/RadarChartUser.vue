<script>
import { ref, onMounted, onUnmounted } from "vue";
import Chart from "chart.js/auto";

export default {
  name: "RadarChartUser",
  setup() {
    const chartCanvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const error = ref(null);
    const subjectData = ref([]);

    const fetchSubjectData = async () => {
      try {
        loading.value = true;
        error.value = null;

        const token = localStorage.getItem("token");
        if (!token) {
          throw new Error("No authentication token found");
        }

        const res = await fetch("http://127.0.0.1:5000/subject-summary", {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        });

        if (!res.ok) throw new Error("Failed to fetch subject data");
        const data = await res.json();
        subjectData.value = data.quiz_list || [];
      } catch (e) {
        error.value = e.message || "Error loading chart data";
        console.error("Error fetching subject data:", e);
      } finally {
        loading.value = false;
      }
    };

    const createChart = () => {
      if (!chartCanvas.value || subjectData.value.length === 0) {
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      const ctx = chartCanvas.value.getContext("2d");

      const chartData = {
        labels: subjectData.value.map((subject) => subject.subject_name),
        datasets: [
          {
            label: "Average Score",
            data: subjectData.value.map((subject) => subject.average_score),
            borderColor: "#93c5fd",
            backgroundColor: "rgba(147, 197, 253, 0.2)",
            borderWidth: 3,
            fill: true,
            pointBackgroundColor: "#93c5fd",
            pointBorderColor: "#ffffff",
            pointBorderWidth: 2,
            pointRadius: 6,
            pointHoverRadius: 8,
          },
        ],
      };

      try {
        chart.value = new Chart(ctx, {
          type: "radar",
          data: chartData,
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false },
              title: {
                display: true,
                text: "Subject Performance Overview",
                color: "#ffffff",
                font: { size: 16, weight: "bold" },
              },
              tooltip: {
                backgroundColor: "rgba(30, 30, 40, 0.95)",
                titleColor: "#ffffff",
                bodyColor: "#ffffff",
                borderColor: "rgba(255, 255, 255, 0.2)",
                borderWidth: 1,
                cornerRadius: 8,
                displayColors: false,
                callbacks: {
                  title: function (context) {
                    return context[0].label;
                  },
                  label: function (context) {
                    return `Average Score: ${context.parsed.r.toFixed(1)}`;
                  },
                },
              },
            },
            scales: {
              r: {
                display: true,
                title: {
                  display: true,
                  text: "Score",
                  color: "#ffffff",
                  font: { size: 12 },
                },
                ticks: {
                  display: false,
                  color: "#ffffff",
                  font: { size: 11 },
                  callback: function (value) {
                    return value.toFixed(0);
                  },
                },
                grid: { color: "rgba(255, 255, 255, 0.1)" },
                angleLines: { color: "rgba(255, 255, 255, 0.1)" },
                pointLabels: {
                  color: "#ffffff",
                  font: { size: 12, weight: "bold" },
                },
                min: 0,
                max: 100,
              },
            },
            elements: {
              point: { hoverBorderWidth: 3 },
              line: { tension: 0.4 },
            },
          },
        });
      } catch (error) {
        console.error("Error creating radar chart:", error);
      }
    };

    onMounted(async () => {
      await fetchSubjectData();
      // Add a small delay to ensure DOM is ready
      await new Promise((resolve) => setTimeout(resolve, 100));
      if (chartCanvas.value && subjectData.value.length > 0) {
        createChart();
      }
    });

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chartCanvas,
      loading,
      error,
      subjectData,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="error" class="chart-error">{{ error }}</div>
      <div v-else-if="subjectData.length === 0" class="chart-no-data">
        No subject data available
      </div>
      <canvas v-else ref="chartCanvas" class="radar-chart"></canvas>
    </div>
  </div>
</template>

<style scoped>
.chart-container {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  padding: 1.5rem;
  margin-top: 2rem;
  position: relative;
}

.chart-section {
  height: 400px;
  position: relative;
}

.chart-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #ffffff;
  font-size: 1.1rem;
}

.chart-error {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #ef4444;
  font-size: 1.1rem;
  text-align: center;
  padding: 1rem;
}

.chart-no-data {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #9ca3af;
  font-size: 1.1rem;
}

.radar-chart {
  width: 100% !important;
  height: 100% !important;
}
</style>
