<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import Chart from "chart.js/auto";

export default {
  name: "BarChart",
  props: {
    quizData: {
      type: Array,
      default: () => [],
    },
  },
  setup(props) {
    const chartCanvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const error = ref(null);

    const createChart = async () => {
      console.log("Creating chart with data:", props.quizData);
      console.log("Canvas element:", chartCanvas.value);

      if (!chartCanvas.value) {
        console.log("Canvas not ready, waiting...");
        return;
      }

      if (props.quizData.length === 0) {
        console.log("No data available");
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      const ctx = chartCanvas.value.getContext("2d");

      // Process the data to create meaningful chart data
      const questionNumbers = props.quizData.map((_, index) => `Q${index + 1}`);
      const timeTakenData = props.quizData.map((item) => item.time_taken || 0);
      const correctAnswers = props.quizData.filter(
        (item) => item.is_correct
      ).length;
      const totalQuestions = props.quizData.length;

      console.log("Processed chart data:", {
        labels: questionNumbers,
        data: timeTakenData,
        correctAnswers,
        totalQuestions,
      });

      const chartData = {
        labels: questionNumbers,
        datasets: [
          {
            label: "Time Taken (seconds)",
            data: timeTakenData,
            backgroundColor: "rgba(99, 102, 241, 0.8)",
            borderColor: "rgba(99, 102, 241, 1)",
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
                text: `Quiz Performance - Time Taken`,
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
                    return `${context.dataset.label}: ${context.parsed.y} seconds`;
                  },
                },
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
            scales: {
              x: {
                ticks: {
                  color: "#ffffff",
                },
                grid: {
                  color: "rgba(255, 255, 255, 0.1)",
                },
              },
              y: {
                ticks: {
                  color: "#ffffff",
                },
                grid: {
                  color: "rgba(255, 255, 255, 0.1)",
                },
                title: {
                  display: true,
                  text: "Time (seconds)",
                  color: "#ffffff",
                },
              },
            },
          },
        });
        console.log("Chart created successfully");
      } catch (error) {
        console.error("Error creating bar chart:", error);
      }
    };

    const updateChart = async () => {
      if (props.quizData.length > 0) {
        loading.value = false;
        await nextTick();
        await createChart();
      }
    };

    watch(() => props.quizData, updateChart, { deep: true });

    onMounted(async () => {
      console.log("BarChart mounted, canvas:", chartCanvas.value);
      if (props.quizData.length > 0) {
        loading.value = false;
        await nextTick();
        await createChart();
      } else {
        loading.value = false;
      }
    });

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chartCanvas,
      loading,
      error,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="error" class="chart-error">{{ error }}</div>
      <div v-else-if="quizData.length === 0" class="chart-no-data">
        No quiz data available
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
