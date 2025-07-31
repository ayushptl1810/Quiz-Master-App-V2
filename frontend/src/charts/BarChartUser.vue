<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import Chart from "chart.js/auto";
import { useToast } from "vue-toastification";

export default {
  name: "BarChartUser",
  props: {
    quiz_data: {
      type: Array,
      default: () => [],
    },
  },
  setup(props) {
    const chart_canvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const toast = useToast();

    const create_chart = async () => {
      if (!chart_canvas.value) {
        toast.error("Canvas not ready, waiting...");
        return;
      }

      if (props.quiz_data.length === 0) {
        toast.error("No data available");
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      const ctx = chart_canvas.value.getContext("2d");

      const question_numbers = props.quiz_data.map(
        (_, index) => `Q${index + 1}`
      );
      const time_taken_data = props.quiz_data.map(
        (item) => item.time_taken || 0
      );
      const correct_answers = props.quiz_data.filter(
        (item) => item.is_correct
      ).length;
      const total_questions = props.quiz_data.length;

      const chart_data = {
        labels: question_numbers,
        datasets: [
          {
            label: "Time Taken (seconds)",
            data: time_taken_data,
            backgroundColor: "rgba(99, 102, 241, 0.8)",
            borderColor: "rgba(99, 102, 241, 1)",
            borderWidth: 1,
          },
        ],
      };

      try {
        chart.value = new Chart(ctx, {
          type: "bar",
          data: chart_data,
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
      } catch (error) {
        toast.error("Error creating bar chart");
      }
    };

    const update_chart = async () => {
      if (props.quiz_data.length > 0) {
        loading.value = false;
        await nextTick();
        await create_chart();
      }
    };

    watch(() => props.quiz_data, update_chart, { deep: true });

    onMounted(async () => {
      if (props.quiz_data.length > 0) {
        loading.value = false;
        await nextTick();
        await create_chart();
      } else {
        loading.value = false;
      }
    });

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chart_canvas,
      loading,
      toast,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="quiz_data.length === 0" class="chart-no-data">
        No quiz data available
      </div>
      <canvas v-else ref="chart_canvas" class="chart"></canvas>
    </div>
  </div>
</template>

<style>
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

.chart {
  width: 100% !important;
  height: 100% !important;
}
</style>
