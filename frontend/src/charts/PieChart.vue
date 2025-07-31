<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import Chart from "chart.js/auto";
import { useToast } from "vue-toastification";

export default {
  name: "PieChart",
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

      const correct_answers = props.quiz_data.filter(
        (item) => item.is_correct === true
      ).length;

      const skipped_questions = props.quiz_data.filter(
        (item) => item.is_correct === null
      ).length;

      const incorrect_answers = props.quiz_data.filter(
        (item) => item.is_correct === false
      ).length;

      const total_questions = props.quiz_data.length;

      const chart_data = {
        labels: ["Correct", "Incorrect", "Skipped"],
        datasets: [
          {
            label: "Quiz Results",
            data: [correct_answers, incorrect_answers, skipped_questions],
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
          data: chart_data,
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
                text: `Quiz Performance - ${correct_answers}/${total_questions} Correct`,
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
      } catch (error) {
        toast.error("Error creating pie chart");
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
