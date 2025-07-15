<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import Chart from "chart.js/auto";

export default {
  name: "PieChart",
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
      console.log("Data:", props.quizData);

      // Process the data to create meaningful chart data
      const correctAnswers = props.quizData.filter(
        (item) => item.is_correct === true
      ).length;
      const skippedAnswers = props.quizData.filter(
        (item) => item.is_correct === null
      ).length;
      const incorrectAnswers = props.quizData.filter(
        (item) => item.is_correct === false
      ).length;

      const totalQuestions = props.quizData.length;

      console.log("Processed pie chart data:", {
        correctAnswers,
        incorrectAnswers,
        skippedAnswers,
        totalQuestions,
      });

      const chartData = {
        labels: ["Correct", "Incorrect", "Skipped"],
        datasets: [
          {
            label: "Quiz Results",
            data: [correctAnswers, incorrectAnswers, skippedAnswers],
            backgroundColor: [
              "rgba(34, 197, 94, 0.8)",
              "rgba(239, 68, 68, 0.8)",
              "rgba(255, 233, 127, 0.8)",
            ],
            borderColor: [
              "rgba(34, 197, 94, 1)",
              "rgba(239, 68, 68, 1)",
              "rgba(255, 233, 127, 1)",
            ],
            borderWidth: 2,
          },
        ],
      };

      try {
        chart.value = new Chart(ctx, {
          type: "pie",
          data: chartData,
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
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
                text: `Quiz Performance - ${correctAnswers}/${totalQuestions} Correct`,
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
                    const total = context.dataset.data.reduce(
                      (a, b) => a + b,
                      0
                    );
                    const percentage = ((context.parsed / total) * 100).toFixed(
                      1
                    );
                    return `${context.parsed} questions (${percentage}%)`;
                  },
                },
              },
            },
            elements: {
              arc: {
                borderWidth: 2,
              },
            },
          },
        });
        console.log("Pie chart created successfully");
      } catch (error) {
        console.error("Error creating pie chart:", error);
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
