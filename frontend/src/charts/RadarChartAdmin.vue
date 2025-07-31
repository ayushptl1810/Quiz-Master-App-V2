<script>
import { ref, watch, nextTick, onUnmounted } from "vue";
import Chart from "chart.js/auto";
import { useToast } from "vue-toastification";

export default {
  name: "RadarChartAdmin",
  props: {
    subject_data: {
      type: Array,
      default: () => [],
    },
  },
  setup(props) {
    const chart_canvas = ref(null);
    const chart = ref(null);
    const toast = useToast();

    const create_chart = async () => {
      if (!chart_canvas.value) {
        toast.error("Canvas not ready, waiting...");
        return;
      }

      if (!props.subject_data || props.subject_data.length === 0) {
        toast.error("No data available");
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      await nextTick();
      const ctx = chart_canvas.value.getContext("2d");
      const radarAxes = [
        "Average Score",
        "Avg Time Taken (s)",
        "Quiz Attempts",
      ];

      const radarData = {
        labels: radarAxes,
        datasets: props.subject_data.map((s, i) => ({
          label: s.subject_name,
          data: [s.avg_score, s.avg_time_taken, s.quiz_attempts],
          fill: true,
          borderColor: `rgba(${50 + i * 30}, ${100 + i * 20}, ${
            200 - i * 20
          }, 0.8)`,
          backgroundColor: `rgba(${50 + i * 30}, ${100 + i * 20}, ${
            200 - i * 20
          }, 0.2)`,
          pointBackgroundColor: `rgba(${50 + i * 30}, ${100 + i * 20}, ${
            200 - i * 20
          }, 1)`,
          pointBorderColor: "#fff",
          pointRadius: 4,
          pointHoverRadius: 6,
        })),
      };

      try {
        chart.value = new Chart(ctx, {
          type: "radar",
          data: radarData,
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
                    return `${context.dataset.label} - ${context.label}: ${context.parsed.r}`;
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
        toast.error("Error creating radar chart");
      }
    };

    watch(
      () => props.subject_data,
      async (newVal) => {
        if (chart.value) chart.value.destroy();
        if (newVal && newVal.length > 0) {
          await nextTick();
          create_chart();
        }
      },
      { deep: true, immediate: true }
    );

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chart_canvas,
      toast,
    };
  },
};
</script>

<template>
  <div class="chart-container admin-chart">
    <div class="chart-section">
      <div
        v-if="!subject_data || subject_data.length === 0"
        class="chart-no-data"
      >
        No subject data available
      </div>
      <canvas v-else ref="chart_canvas" class="chart"></canvas>
    </div>
  </div>
</template>

<style>
.admin-chart {
  margin-top: 0;
}
</style>
