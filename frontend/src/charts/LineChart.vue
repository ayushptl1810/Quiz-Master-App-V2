<script>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { Chart, registerables } from "chart.js";

Chart.register(...registerables);

export default {
  name: "LineChart",
  props: {
    authToken: {
      type: String,
      required: true,
    },
  },
  setup(props) {
    const showFilterBox = ref(false);
    const selectedSubject = ref("All Subjects");
    const dateRange = ref({ start: "", end: "" });
    const subjectHover = ref(false);
    const subjectPopupHover = ref(false);
    const dateHover = ref(false);
    const datePopupHover = ref(false);
    const dateInputFocused = ref(false);
    const chartCanvas = ref(null);
    let chart = null;

    const loading = ref(true);
    const error = ref("");
    const quizData = ref([]);
    const subjects = ref(["All Subjects"]);

    // Fetch quiz data from backend
    const fetchQuizData = async () => {
      loading.value = true;
      error.value = "";
      try {
        const res = await fetch("http://127.0.0.1:5000/completed-quizzes", {
          headers: {
            Authorization: `Bearer ${props.authToken}`,
          },
        });
        if (!res.ok) throw new Error("Failed to fetch quiz data");
        const data = await res.json();
        quizData.value = data.completed_quizzes || [];

        const subjectSet = new Set(["All Subjects"]);

        quizData.value.forEach((q) => {
          subjectSet.add(q.subject);
        });

        subjects.value = Array.from(subjectSet);
      } catch (e) {
        error.value = e.message || "Error loading chart data";
      } finally {
        loading.value = false;
      }
    };

    const selectSubject = (subject) => {
      selectedSubject.value = subject;
      subjectHover.value = false;
      subjectPopupHover.value = false;
      updateChart();
    };

    const onDateInput = (type, e) => {
      dateRange.value[type] = e.target.value;
      updateChart();
    };

    const clearDate = (e) => {
      e.stopPropagation();
      dateRange.value.start = "";
      dateRange.value.end = "";
      updateChart();
    };

    const showDatePopup = computed(
      () => dateHover.value || datePopupHover.value || dateInputFocused.value
    );

    const getFilteredQuizData = () => {
      let filtered = [...quizData.value];
      if (selectedSubject.value !== "All Subjects") {
        filtered = filtered.filter(
          (quiz) => quiz.subject === selectedSubject.value
        );
      }

      if (dateRange.value.start || dateRange.value.end) {
        filtered = filtered.filter((quiz) => {
          const quizDate = new Date(quiz.attempt_date);
          const startDate = dateRange.value.start
            ? new Date(dateRange.value.start)
            : null;
          const endDate = dateRange.value.end
            ? new Date(dateRange.value.end)
            : null;
          if (startDate && quizDate < startDate) return false;
          if (endDate && quizDate > endDate) return false;
          return true;
        });
      }

      // Sort by date (most recent first, then reverse for chart)
      const sorted = filtered
        .sort((a, b) => new Date(b.attempt_date) - new Date(a.attempt_date))
        .reverse();

      return sorted;
    };

    const createChart = () => {
      const filteredData = getFilteredQuizData();

      if (!chartCanvas.value || filteredData.length === 0) {
        return;
      }

      if (chart) {
        chart.destroy();
      }

      const ctx = chartCanvas.value.getContext("2d");

      const chartData = {
        labels: filteredData.map((quiz) => {
          const date = new Date(quiz.attempt_date);
          return date.toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
          });
        }),
        datasets: [
          {
            label: "Quiz Scores",
            data: filteredData.map((quiz) => {
              return quiz.total_score_percentage;
            }),
            borderColor: "#93c5fd",
            backgroundColor: "rgba(147, 197, 253, 0.1)",
            borderWidth: 3,
            fill: true,
            tension: 0.4,
            pointBackgroundColor: "#93c5fd",
            pointBorderColor: "#ffffff",
            pointBorderWidth: 2,
            pointRadius: 6,
            pointHoverRadius: 8,
          },
        ],
      };

      chart = new Chart(ctx, {
        type: "line",
        data: chartData,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            title: {
              display: true,
              text: "Quiz Performance Over Time",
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
                  const index = context[0].dataIndex;
                  const quiz = filteredData[index];
                  return `${quiz.subject} - ${new Date(
                    quiz.attempt_date
                  ).toLocaleDateString()}`;
                },
                label: function (context) {
                  return `Score: ${context.parsed.y}%`;
                },
              },
            },
          },
          scales: {
            x: {
              display: true,
              title: {
                display: true,
                text: "Quiz Date",
                color: "#ffffff",
                font: { size: 12 },
              },
              ticks: { color: "#ffffff", font: { size: 11 } },
              grid: { color: "rgba(255, 255, 255, 0.1)", drawBorder: false },
            },
            y: {
              display: true,
              title: {
                display: true,
                text: "Score (%)",
                color: "#ffffff",
                font: { size: 12 },
              },
              ticks: {
                color: "#ffffff",
                font: { size: 11 },
                callback: function (value) {
                  return value + "%";
                },
              },
              grid: { color: "rgba(255, 255, 255, 0.1)", drawBorder: false },
              min: 0,
              max: 100,
            },
          },
          interaction: { intersect: false, mode: "index" },
          elements: { point: { hoverBorderWidth: 3 } },
        },
      });
    };

    const updateChart = () => {
      if (chartCanvas.value && getFilteredQuizData().length > 0) createChart();
    };

    onMounted(async () => {
      await fetchQuizData();
      // Add a small delay to ensure DOM is ready
      await new Promise((resolve) => setTimeout(resolve, 100));
      if (chartCanvas.value && getFilteredQuizData().length > 0) {
        createChart();
      }
    });

    onUnmounted(() => {
      if (chart) chart.destroy();
    });

    // Watch for data changes (e.g., after fetch)
    watch(quizData, () => {
      if (
        !loading.value &&
        !error.value &&
        chartCanvas.value &&
        getFilteredQuizData().length > 0
      )
        createChart();
    });

    return {
      showFilterBox,
      selectedSubject,
      dateRange,
      subjects,
      selectSubject,
      onDateInput,
      clearDate,
      subjectHover,
      subjectPopupHover,
      dateHover,
      datePopupHover,
      dateInputFocused,
      showDatePopup,
      chartCanvas,
      loading,
      error,
      quizData,
    };
  },
};
</script>

<template>
  <div class="chart-container">
    <div class="filter-section">
      <div class="filter-container">
        <button
          class="filter-btn"
          @click="showFilterBox = !showFilterBox"
          :class="{ active: showFilterBox }"
        >
          <span class="tag">{{ selectedSubject }}</span>
          <span class="tag">
            <template v-if="dateRange.start || dateRange.end">
              {{ dateRange.start ? dateRange.start : "..." }} to
              {{ dateRange.end ? dateRange.end : "..." }}
            </template>
            <template v-else> All Dates </template>
          </span>
        </button>
        <div v-if="showFilterBox" class="filter-dropdown">
          <div class="filter-labels-vertical">
            <div
              class="filter-label clickable"
              @mouseenter="subjectHover = true"
              @mouseleave="subjectHover = false"
            >
              Subject
              <div
                v-if="subjectHover || subjectPopupHover"
                class="subject-dropdown floating-dropdown right-align"
                @mouseenter="subjectPopupHover = true"
                @mouseleave="subjectPopupHover = false"
              >
                <div
                  v-for="subject in subjects"
                  :key="subject"
                  class="dropdown-option"
                  @click="selectSubject(subject)"
                  :class="{ selected: selectedSubject === subject }"
                >
                  <span class="subject-name">{{ subject }}</span>
                </div>
              </div>
            </div>
            <div class="vertical-divider-horizontal"></div>
            <div
              class="filter-label clickable"
              @mouseenter="dateHover = true"
              @mouseleave="dateHover = false"
            >
              Date
              <div
                v-if="showDatePopup"
                class="date-input-hover right-align"
                @mouseenter="datePopupHover = true"
                @mouseleave="datePopupHover = false"
              >
                <div class="date-range-label">Start Date</div>
                <input
                  type="date"
                  class="date-input"
                  :value="dateRange.start"
                  @input="onDateInput('start', $event)"
                  @focus="dateInputFocused = true"
                  @blur="dateInputFocused = false"
                />
                <div class="date-range-label">End Date</div>
                <input
                  type="date"
                  class="date-input"
                  :value="dateRange.end"
                  @input="onDateInput('end', $event)"
                  @focus="dateInputFocused = true"
                  @blur="dateInputFocused = false"
                />
                <button
                  v-if="dateRange.start || dateRange.end"
                  class="clear-date"
                  @click="clearDate"
                >
                  x
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="chart-section">
      <div v-if="loading" class="chart-loading">Loading chart...</div>
      <div v-else-if="error" class="chart-error">{{ error }}</div>
      <div v-else-if="quizData.length === 0" class="chart-no-data">
        No quizzes attempted
      </div>
      <canvas v-else ref="chartCanvas" class="quiz-chart"></canvas>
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

.filter-section {
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.chart-section {
  height: 400px;
  position: relative;
}

.filter-container {
  position: relative;
  margin-bottom: 0;
}

.filter-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
}

.filter-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.filter-btn.active {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.3);
}

.tag {
  background: rgba(255, 255, 255, 0.15);
  border-radius: 0.4rem;
  padding: 0.3rem 0.8rem;
  font-size: 0.95rem;
  font-weight: 500;
  color: #fff;
  margin-right: 0.3rem;
}

.filter-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  z-index: 1000;
  background: #071a45;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.5rem;
  padding: 1rem 0.5rem;
  margin-top: 0.5rem;
  min-width: 220px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.filter-labels-vertical {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  width: 100%;
  gap: 0.5rem;
}

.filter-label {
  color: white;
  font-size: 1rem;
  font-weight: 600;
  text-align: left;
  padding: 0.7rem 1rem;
  position: relative;
  cursor: pointer;
  transition: background 0.2s;
  background: transparent;
}

.filter-label.clickable:hover {
  background: rgba(255, 255, 255, 0.08);
}

.vertical-divider-horizontal {
  height: 1px;
  background: rgba(255, 255, 255, 0.15);
  margin: 0.2rem 0 0.2rem 0;
  width: 100%;
}

.subject-dropdown.right-align,
.date-input-hover.right-align {
  position: absolute;
  left: 100%;
  top: 0;
  background: rgba(30, 30, 40, 0.98);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  z-index: 2000;
  min-width: 200px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18);
  padding: 0.5rem 1rem;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}

.date-input-hover {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 0.5rem;
}

.date-range-label {
  color: #fff;
  font-size: 0.85rem;
  margin-bottom: 0.1rem;
  margin-top: 0.2rem;
}

.date-input {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 0.4rem;
  color: #fff;
  padding: 0.5rem 1rem;
  font-size: 1rem;
}

.clear-date {
  background: transparent;
  border: none;
  color: #fff;
  font-size: 1.2rem;
  cursor: pointer;
  margin-top: 0.5rem;
  align-self: flex-end;
}

.dropdown-option {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.dropdown-option:last-child {
  border-bottom: none;
}

.dropdown-option:hover {
  background: rgba(255, 255, 255, 0.15);
}

.dropdown-option.selected {
  background: rgba(255, 255, 255, 0.2);
}

.subject-name {
  flex: 1;
  font-weight: 500;
}

.quiz-chart {
  width: 100% !important;
  height: 100% !important;
}

.chart-loading,
.chart-error,
.chart-no-data {
  color: #fff;
  text-align: center;
  font-size: 1.1rem;
  padding: 2rem 0;
}
</style>
