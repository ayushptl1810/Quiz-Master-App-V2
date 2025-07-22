<script>
import { ref, watch, nextTick, onUnmounted } from "vue";
import Chart from "chart.js/auto";

export default {
  name: "RadarChartAdmin",
  props: {
    subjectData: {
      type: Array,
      default: () => [],
    },
  },
  setup(props) {
    const chartCanvas = ref(null);
    const chart = ref(null);

    const createChart = async () => {
      if (!chartCanvas.value) return;
      if (!props.subjectData || props.subjectData.length === 0) return;
      if (chart.value) chart.value.destroy();
      await nextTick();
      const ctx = chartCanvas.value.getContext("2d");
      const radarAxes = [
        "Average Score",
        "Avg Time Taken (s)",
        "Quiz Attempts",
      ];
      const radarData = {
        labels: radarAxes,
        datasets: props.subjectData.map((s, i) => ({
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
        console.error("Error creating radar chart:", error);
      }
    };

    watch(
      () => props.subjectData,
      async (newVal) => {
        if (chart.value) chart.value.destroy();
        if (newVal && newVal.length > 0) {
          await nextTick();
          createChart();
        }
      },
      { deep: true, immediate: true }
    );

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chartCanvas,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div
        v-if="!subjectData || subjectData.length === 0"
        class="chart-no-data"
      >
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
  position: relative;
}

.chart-section {
  height: 400px;
  position: relative;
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
