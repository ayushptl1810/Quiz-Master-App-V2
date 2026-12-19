<script>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { Chart, registerables } from "chart.js";
import axios from "axios";
import { useToast } from "vue-toastification";

Chart.register(...registerables);

export default {
  name: "LineChart",
  props: {
    token: {
      type: String,
      required: true,
    },
  },
  setup(props) {
    const toast = useToast();
    const show_filter_box = ref(false);
    const selected_subject = ref("All Subjects");
    const date_range = ref({ start: "", end: "" });
    const subject_hover = ref(false);
    const subject_popup_hover = ref(false);
    const date_hover = ref(false);
    const date_popup_hover = ref(false);
    const date_input_focused = ref(false);
    const chart_canvas = ref(null);
    let chart = null;

    const loading = ref(true);
    const quiz_data = ref([]);
    const subjects = ref(["All Subjects"]);

    const fetch_completed_quizzes = async () => {
      loading.value = true;
      try {
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/completed-quizzes`,
          {
            headers: {
              Authorization: `Bearer ${props.token}`,
            },
          }
        );
        quiz_data.value = data.completed_quizzes || [];

        const subject_set = new Set(["All Subjects"]);

        quiz_data.value.forEach((q) => {
          subject_set.add(q.subject);
        });

        subjects.value = Array.from(subject_set);
      } catch (e) {
        toast.error("Error loading chart data");
      } finally {
        loading.value = false;
      }
    };

    const select_subject = (subject) => {
      selected_subject.value = subject;
      subject_hover.value = false;
      subject_popup_hover.value = false;
      update_chart();
    };

    const update_date_filter = (type, e) => {
      date_range.value[type] = e.target.value;
      update_chart();
    };

    const clear_date_range = (e) => {
      e.stopPropagation();
      date_range.value.start = "";
      date_range.value.end = "";
      update_chart();
    };

    const show_date_popup = computed(
      () =>
        date_hover.value || date_popup_hover.value || date_input_focused.value
    );

    const apply_filters = () => {
      let filtered = [...quiz_data.value];

      if (selected_subject.value !== "All Subjects") {
        filtered = filtered.filter(
          (quiz) => quiz.subject === selected_subject.value
        );
      }

      if (date_range.value.start || date_range.value.end) {
        filtered = filtered.filter((quiz) => {
          const attempt_date = new Date(quiz.attempt_date);

          const start_date = date_range.value.start
            ? new Date(date_range.value.start)
            : null;

          const end_date = date_range.value.end
            ? new Date(date_range.value.end)
            : null;

          if (start_date && attempt_date < start_date) return false;
          if (end_date && attempt_date > end_date) return false;
          return true;
        });
      }

      const sorted = filtered
        .sort((a, b) => new Date(b.attempt_date) - new Date(a.attempt_date))
        .reverse();

      return sorted;
    };

    const create_chart = () => {
      const filtered_data = apply_filters();

      if (!chart_canvas.value || filtered_data.length === 0) {
        toast.error("No data available");
        return;
      }

      if (chart) {
        chart.destroy();
      }

      const ctx = chart_canvas.value.getContext("2d");

      const chart_data = {
        labels: filtered_data.map((quiz) => {
          const date = new Date(quiz.attempt_date);
          return date.toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
          });
        }),
        datasets: [
          {
            label: "Quiz Scores",
            data: filtered_data.map((quiz) => {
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
        data: chart_data,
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
                  const quiz = filtered_data[index];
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

    const update_chart = () => {
      if (chart_canvas.value && apply_filters().length > 0) create_chart();
    };

    onMounted(async () => {
      await fetch_completed_quizzes();
      await new Promise((resolve) => setTimeout(resolve, 100));
      if (chart_canvas.value && apply_filters().length > 0) {
        create_chart();
      }
    });

    onUnmounted(() => {
      if (chart) chart.destroy();
    });

    watch(quiz_data, () => {
      if (!loading.value && chart_canvas.value && apply_filters().length > 0)
        create_chart();
    });

    return {
      show_filter_box,
      selected_subject,
      date_range,
      subjects,
      select_subject,
      update_date_filter,
      clear_date_range,
      subject_hover,
      subject_popup_hover,
      date_hover,
      date_popup_hover,
      date_input_focused,
      show_date_popup,
      chart_canvas,
      loading,
      toast,
      quiz_data,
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
          @click="show_filter_box = !show_filter_box"
          :class="{ active: show_filter_box }"
        >
          <span class="tag">{{ selected_subject }}</span>
          <span class="tag">
            <template v-if="date_range.start || date_range.end">
              {{ date_range.start ? date_range.start : "..." }} to
              {{ date_range.end ? date_range.end : "..." }}
            </template>
            <template v-else> All Dates </template>
          </span>
        </button>
        <div v-if="show_filter_box" class="filter-dropdown">
          <div class="filter-labels-vertical">
            <div
              class="filter-label clickable"
              @mouseenter="subject_hover = true"
              @mouseleave="subject_hover = false"
            >
              Subject
              <div
                v-if="subject_hover || subject_popup_hover"
                class="subject-dropdown floating-dropdown right-align"
                @mouseenter="subject_popup_hover = true"
                @mouseleave="subject_popup_hover = false"
              >
                <div
                  v-for="subject in subjects"
                  :key="subject"
                  class="dropdown-option"
                  @click="select_subject(subject)"
                  :class="{ selected: selected_subject === subject }"
                >
                  <span class="subject-name">{{ subject }}</span>
                </div>
              </div>
            </div>
            <div class="vertical-divider-horizontal"></div>
            <div
              class="filter-label clickable"
              @mouseenter="date_hover = true"
              @mouseleave="date_hover = false"
            >
              Date
              <div
                v-if="show_date_popup"
                class="date-input-hover right-align"
                @mouseenter="date_popup_hover = true"
                @mouseleave="date_popup_hover = false"
              >
                <div class="date-range-label">Start Date</div>
                <input
                  type="date"
                  class="date-input"
                  :value="date_range.start"
                  @input="update_date_filter('start', $event)"
                  @focus="date_input_focused = true"
                  @blur="date_input_focused = false"
                />
                <div class="date-range-label">End Date</div>
                <input
                  type="date"
                  class="date-input"
                  :value="date_range.end"
                  @input="update_date_filter('end', $event)"
                  @focus="date_input_focused = true"
                  @blur="date_input_focused = false"
                />
                <button
                  v-if="date_range.start || date_range.end"
                  class="clear-date"
                  @click="clear_date_range"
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
      <div v-else-if="quiz_data.length === 0" class="chart-no-data">
        No quizzes attempted
      </div>
      <canvas v-else ref="chart_canvas" class="chart"></canvas>
    </div>
  </div>
</template>

<style scoped>
.filter-section {
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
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
  background: #071a45;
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
  background: #071a45;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 0.4rem;
  color: #fff;
  padding: 0.5rem 1rem;
  font-size: 1rem;
  margin-bottom: 0.5rem;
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
</style>
