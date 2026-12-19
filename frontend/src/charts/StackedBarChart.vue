<script>
import { ref, onMounted, onUnmounted } from "vue";
import Chart from "chart.js/auto";
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "StackedBarChart",
  setup() {
    const chart_canvas = ref(null);
    const chart = ref(null);
    const loading = ref(true);
    const toast = useToast();
    const subject_data = ref([]);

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
            label: "Correct Questions",
            data: subject_data.value.map(
              (subject) => subject.correct_questions
            ),
            backgroundColor: "#10b981",
            borderColor: "#10b981",
            borderWidth: 1,
          },
          {
            label: "Incorrect Questions",
            data: subject_data.value.map(
              (subject) => subject.incorrect_questions
            ),
            backgroundColor: "#ef4444",
            borderColor: "#ef4444",
            borderWidth: 1,
          },
          {
            label: "Skipped Questions",
            data: subject_data.value.map(
              (subject) => subject.skipped_questions
            ),
            backgroundColor: "#f59e0b",
            borderColor: "#f59e0b",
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
        toast.error("Error creating stacked bar chart");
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
