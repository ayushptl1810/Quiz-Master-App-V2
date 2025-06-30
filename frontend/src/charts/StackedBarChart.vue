<script>
import { ref, onMounted, onUnmounted } from "vue";
import Chart from "chart.js/auto";

export default {
  name: "StackedBarChart",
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
            label: "Correct Questions",
            data: subjectData.value.map((subject) => subject.correct_questions),
            backgroundColor: "#10b981", // Green for correct
            borderColor: "#10b981",
            borderWidth: 1,
          },
          {
            label: "Incorrect Questions",
            data: subjectData.value.map(
              (subject) => subject.incorrect_questions
            ),
            backgroundColor: "#ef4444", // Red for incorrect
            borderColor: "#ef4444",
            borderWidth: 1,
          },
          {
            label: "Skipped Questions",
            data: subjectData.value.map((subject) => subject.skipped_questions),
            backgroundColor: "#f59e0b", // Orange for skipped
            borderColor: "#f59e0b",
            borderWidth: 1,
          },
        ],
      };

      try {
        chart.value = new Chart(ctx, {
          type: "bar",
          data: chartData,
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                display: true,
                position: "top",
                labels: {
                  color: "#ffffff",
                  font: { size: 12 },
                  usePointStyle: true,
                  padding: 20,
                },
              },
              title: {
                display: true,
                text: "Question Performance by Subject",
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
                displayColors: true,
                callbacks: {
                  title: function (context) {
                    return context[0].label;
                  },
                  label: function (context) {
                    return `${context.dataset.label}: ${context.parsed.y}`;
                  },
                },
              },
            },
            scales: {
              x: {
                stacked: true,
                display: true,
                title: {
                  display: true,
                  text: "Subjects",
                  color: "#ffffff",
                  font: { size: 12 },
                },
                ticks: {
                  color: "#ffffff",
                  font: { size: 11 },
                },
                grid: {
                  color: "rgba(255, 255, 255, 0.1)",
                  drawBorder: false,
                },
              },
              y: {
                stacked: true,
                display: true,
                title: {
                  display: true,
                  text: "Number of Questions",
                  color: "#ffffff",
                  font: { size: 12 },
                },
                ticks: {
                  color: "#ffffff",
                  font: { size: 11 },
                  callback: function (value) {
                    return value.toFixed(0);
                  },
                },
                grid: {
                  color: "rgba(255, 255, 255, 0.1)",
                  drawBorder: false,
                },
                min: 0,
              },
            },
            interaction: {
              intersect: false,
              mode: "index",
            },
            elements: {
              bar: {
                borderRadius: 4,
              },
            },
          },
        });
      } catch (error) {
        console.error("Error creating stacked bar chart:", error);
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
      <canvas v-else ref="chartCanvas" class="stacked-bar-chart"></canvas>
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

.stacked-bar-chart {
  width: 100% !important;
  height: 100% !important;
}
</style>
