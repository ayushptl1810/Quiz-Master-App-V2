<script>
import { ref, onMounted, onUnmounted, watch, nextTick } from "vue";
import Chart from "chart.js/auto";
import { useToast } from "vue-toastification";

export default {
  name: "BarChartAdmin",
  props: {
    subjectData: {
      type: Array,
      default: () => [],
    },
  },
  setup(props) {
    const chartCanvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const toast = useToast();

    const createChart = async () => {
      if (!chartCanvas.value) {
        toast.error("Canvas not ready, waiting...");
        return;
      }

      if (props.subjectData.length === 0) {
        toast.error("No data available");
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      const ctx = chartCanvas.value.getContext("2d");

      const chartData = {
        labels: props.subjectData.map((item) => item.subject_name),
        datasets: [
          {
            label: "Quiz Attempts",
            data: props.subjectData.map((item) => item.quiz_attempts),
            backgroundColor: "rgba(255, 99, 132, 0.8)",
            borderColor: "rgba(255, 99, 132, 1)",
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
                text: `Quiz Performance - Number of Attempts`,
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
                    return `${context.dataset.label}: ${context.parsed.y} attempts`;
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
                  stepSize: 1,
                },
                grid: {
                  color: "rgba(255, 255, 255, 0.1)",
                },
                title: {
                  display: true,
                  text: "Number of Attempts",
                  color: "#ffffff",
                },
                min: 0,
                max: 10,
              },
            },
          },
        });
      } catch (error) {
        toast.error("Error creating bar chart");
      }
    };

    const updateChart = async () => {
      if (props.subjectData.length > 0) {
        loading.value = false;
        await nextTick();
        await createChart();
      }
    };

    watch(() => props.subjectData, updateChart, { deep: true });

    onMounted(async () => {
      if (props.subjectData.length > 0) {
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
      toast,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="subjectData.length === 0" class="chart-no-data">
        No quiz data available
      </div>
      <canvas v-else ref="chartCanvas" class="bar-chart"></canvas>
    </div>
  </div>
</template>
