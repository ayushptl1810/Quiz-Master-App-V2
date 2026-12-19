<script>
import { ref, onMounted, onUnmounted } from "vue";
import Chart from "chart.js/auto";
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "RadarChartUser",
  setup() {
    const chart_canvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const subject_data = ref([]);
    const toast = useToast();

    const fetch_subject_data_func = async () => {
      try {
        loading.value = true;

        const token = localStorage.getItem("token");
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/subject-summary`,
          {
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );
        subject_data.value = data.quiz_list || [];
      } catch (e) {
        toast.error("Error loading chart data");
      } finally {
        loading.value = false;
      }
    };

    const create_chart = () => {
      if (!chart_canvas.value || subject_data.value.length === 0) {
        toast.error("No data available");
        return;
      }

      if (chart.value) {
        chart.value.destroy();
      }

      const ctx = chart_canvas.value.getContext("2d");

      const chart_data = {
        labels: subject_data.value.map((subject) => subject.subject_name),
        datasets: [
          {
            label: "Average Score",
            data: subject_data.value.map((subject) => subject.average_score),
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
          data: chart_data,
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
        toast.error("Error creating radar chart");
      }
    };

    onMounted(async () => {
      await fetch_subject_data_func();
      await new Promise((resolve) => setTimeout(resolve, 100));
      if (chart_canvas.value && subject_data.value.length > 0) {
        create_chart();
      }
    });

    onUnmounted(() => {
      if (chart.value) chart.value.destroy();
    });

    return {
      chart_canvas,
      loading,
      toast,
      subject_data,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="subject_data.length === 0" class="chart-no-data">
        No subject data available
      </div>
      <canvas v-else ref="chart_canvas" class="chart"></canvas>
    </div>
  </div>
</template>
