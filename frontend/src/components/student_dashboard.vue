<script>
import { ref } from "vue";
import quizList from "./quizList.vue";

export default {
  name: "StudentDashboard",
  components: {
    quizList,
  },

  setup() {
    const show_filters = ref(false);
    const assigned_quiz_ref = ref(null);
    const completed_quiz_ref = ref(null);
    const search_query = ref("");

    const filters = ref({
      question_count: {
        min: "",
        max: "",
      },
      duration: {
        min: "",
        max: "",
      },
      date_range: {
        start: "",
        end: "",
      },
    });

    const apply_filters = () => {
      const filter_data_func = {
        question_count: {
          min: filters.value.question_count.min
            ? parseInt(filters.value.question_count.min)
            : null,
          max: filters.value.question_count.max
            ? parseInt(filters.value.question_count.max)
            : null,
        },

        duration: {
          min: filters.value.duration.min
            ? parseInt(filters.value.duration.min)
            : null,
          max: filters.value.duration.max
            ? parseInt(filters.value.duration.max)
            : null,
        },

        date_range: {
          start: filters.value.date_range.start || null,
          end: filters.value.date_range.end || null,
        },
      };

      if (assigned_quiz_ref.value) {
        assigned_quiz_ref.value.apply_filters(filter_data_func);
      }

      if (completed_quiz_ref.value) {
        completed_quiz_ref.value.apply_filters(filter_data_func);
      }
      show_filters.value = false;
    };

    const reset_filters = () => {
      filters.value = {
        question_count: { min: "", max: "" },
        duration: { min: "", max: "" },
        date_range: { start: "", end: "" },
      };

      if (assigned_quiz_ref.value) {
        assigned_quiz_ref.value.reset_filters();
      }

      if (completed_quiz_ref.value) {
        completed_quiz_ref.value.reset_filters();
      }
    };

    const search_func = () => {
      if (assigned_quiz_ref.value) {
        assigned_quiz_ref.value.search_filter_func(search_query.value);
      }

      if (completed_quiz_ref.value) {
        completed_quiz_ref.value.search_filter_func(search_query.value);
      }
    };

    const clear_filter_func = () => {
      search_query.value = "";
      if (assigned_quiz_ref.value) {
        assigned_quiz_ref.value.clear_filter_func();
      }

      if (completed_quiz_ref.value) {
        completed_quiz_ref.value.clear_filter_func();
      }
    };

    return {
      show_filters,
      filters,
      search_query,
      apply_filters,
      reset_filters,
      search_func,
      clear_filter_func,
      assigned_quiz_ref,
      completed_quiz_ref,
    };
  },
};
</script>

<template>
  <h1 class="h2 mt-3 mb-4 pb-2">Dashboard</h1>
  <div class="filter-grp">
    <div class="filter-container">
      <button
        class="filter-btn"
        @click="show_filters = !show_filters"
        :class="{ active: show_filters }"
      >
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <path
            d="M3 4C3 3.44772 3.44772 3 4 3H20C20.5523 3 21 3.44772 21 4V6.58579C21 6.851 20.8946 7.10536 20.7071 7.29289L14 14V21C14 21.5523 13.5523 22 13 22H11C10.4477 22 10 21.5523 10 21V14L3.29289 7.29289C3.10536 7.10536 3 6.851 3 6.58579V4Z"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
        Filters
      </button>

      <div v-if="show_filters" class="filter-dropdown">
        <div class="filter-section">
          <h4>Number of Questions</h4>
          <div class="range-inputs">
            <input
              type="number"
              class="form-control"
              v-model="filters.question_count.min"
              placeholder="Min"
              min="0"
            />
            <span>to</span>
            <input
              type="number"
              class="form-control"
              v-model="filters.question_count.max"
              placeholder="Max"
              min="0"
            />
          </div>
        </div>

        <div class="filter-section">
          <h4>Duration (minutes)</h4>
          <div class="range-inputs">
            <input
              type="number"
              class="form-control"
              v-model="filters.duration.min"
              placeholder="Min"
              min="0"
            />
            <span>to</span>
            <input
              type="number"
              class="form-control"
              v-model="filters.duration.max"
              placeholder="Max"
              min="0"
            />
          </div>
        </div>

        <div class="filter-section">
          <h4>Date Assigned</h4>
          <div class="date-inputs">
            <div class="input-icon-wrapper">
              <input
                type="date"
                v-model="filters.date_range.start"
                class="form-control"
              />
              <span class="input-icon">
                <svg
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                  <g
                    id="SVGRepo_tracerCarrier"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  ></g>
                  <g id="SVGRepo_iconCarrier">
                    <path
                      d="M20 10V7C20 5.89543 19.1046 5 18 5H6C4.89543 5 4 5.89543 4 7V10M20 10V19C20 20.1046 19.1046 21 18 21H6C4.89543 21 4 20.1046 4 19V10M20 10H4M8 3V7M16 3V7"
                      stroke="#888"
                      stroke-width="2"
                      stroke-linecap="round"
                    ></path>
                    <rect
                      x="6"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                    <rect
                      x="10.5"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                    <rect
                      x="15"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                  </g>
                </svg>
              </span>
            </div>
            <span>to</span>
            <div class="input-icon-wrapper">
              <input
                type="date"
                v-model="filters.date_range.end"
                class="form-control"
              />
              <span class="input-icon">
                <svg
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                  <g
                    id="SVGRepo_tracerCarrier"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  ></g>
                  <g id="SVGRepo_iconCarrier">
                    <path
                      d="M20 10V7C20 5.89543 19.1046 5 18 5H6C4.89543 5 4 5.89543 4 7V10M20 10V19C20 20.1046 19.1046 21 18 21H6C4.89543 21 4 20.1046 4 19V10M20 10H4M8 3V7M16 3V7"
                      stroke="#888"
                      stroke-width="2"
                      stroke-linecap="round"
                    ></path>
                    <rect
                      x="6"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                    <rect
                      x="10.5"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                    <rect
                      x="15"
                      y="12"
                      width="3"
                      height="3"
                      rx="0.5"
                      fill="#888"
                    ></rect>
                  </g>
                </svg>
              </span>
            </div>
          </div>
        </div>

        <div class="filter-actions">
          <button class="btn-reset" @click="reset_filters">Reset</button>
          <button class="btn-apply" @click="apply_filters">
            Apply Filters
          </button>
        </div>
      </div>
    </div>
    <div class="input-icon-wrapper">
      <input
        class="form-control"
        placeholder="Search by subject or chapter"
        v-model="search_query"
        @input="search_func"
        @keyup.enter="search_func"
      />
      <span class="input-icon">
        <svg
          viewBox="0 0 24 24"
          width="24"
          height="24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          stroke="#ffffff"
        >
          <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
          <g
            id="SVGRepo_tracerCarrier"
            stroke-linecap="round"
            stroke-linejoin="round"
          ></g>
          <g id="SVGRepo_iconCarrier">
            <path
              fill-rule="evenodd"
              clip-rule="evenodd"
              d="M10 5C7.23858 5 5 7.23858 5 10C5 12.7614 7.23858 15 10 15C11.381 15 12.6296 14.4415 13.5355 13.5355C14.4415 12.6296 15 11.381 15 10C15 7.23858 12.7614 5 10 5ZM3 10C3 6.13401 6.13401 3 10 3C13.866 3 17 6.13401 17 10C17 11.5719 16.481 13.0239 15.6063 14.1921L20.7071 19.2929C21.0976 19.6834 21.0976 20.3166 20.7071 20.7071C20.3166 21.0976 19.6834 21.0976 19.2929 20.7071L14.1921 15.6063C13.0239 16.481 11.5719 17 10 17C6.13401 17 3 13.866 3 10Z"
              fill="#ffffff"
            ></path>
          </g>
        </svg>
      </span>
      <button
        v-if="search_query"
        @click="clear_filter_func"
        class="clear-search-btn"
        title="Clear search"
      >
        x
      </button>
    </div>
  </div>

  <h1 class="h2 mt-3 mb-4 pb-2">Assigned Quizzes</h1>
  <div class="quiz-list">
    <quizList :is_completed="false" ref="assigned_quiz_ref" />
  </div>

  <h1 class="h2 mt-3 mb-4 pb-2">Completed Quizzes</h1>
  <div class="quiz-list">
    <quizList :is_completed="true" ref="completed_quiz_ref" />
  </div>
</template>

<style scoped>
.filter-grp {
  display: flex;
  gap: 1rem;
}

.filter-container {
  position: relative;
  margin-bottom: 1rem;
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

.input-icon-wrapper {
  position: relative;
  width: 100%;

  input {
    width: 100%;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
  }
}

input[type="number"]::-webkit-inner-spin-button,
input[type="number"]::-webkit-outer-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.input-icon {
  position: absolute;
  top: 1.85rem;
  left: 0.8rem;
  transform: translateY(-50%);
  pointer-events: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #888;
}

.form-control {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border: 1px solid white;
  color: white;
  padding: 1rem;
  border-radius: 0.75rem;
}

.form-control:focus {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border: 1px solid white;
}

.filter-section {
  margin-bottom: 1rem;

  h4 {
    color: white;
    margin-bottom: 0.5rem;
    font-size: 0.9rem;
  }
}

.range-inputs,
.date-inputs {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.filter-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.btn-reset,
.btn-apply {
  padding: 0.5rem 1rem;
  border-radius: 0.25rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-reset {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
}

.btn-reset:hover {
  background: rgba(255, 255, 255, 0.1);
}

.btn-apply {
  background: #020202;
  border: none;
  color: white;
}

.btn-apply:hover {
  background: #201f1f;
}

input::placeholder {
  color: #888;
}

.date-inputs input {
  width: 100%;
  padding-left: 2.5rem;
  padding-right: 2.5rem;
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border: 1px solid white;
  color: white;
  color: #888888;
  border-radius: 0.75rem;
}

.date-inputs input[type="date"]::-webkit-calendar-picker-indicator {
  opacity: 0;
  position: absolute;
  left: 0;
  width: 100%;
  height: 100%;
  cursor: pointer;
}

.date-inputs .input-icon {
  position: absolute;
  top: 50%;
  left: 0.75rem;
  transform: translateY(-50%);
  pointer-events: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #888;
}

.quiz-list {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.clear-search-btn {
  position: absolute;
  top: 17%;
  right: 0.75rem;
  background: none;
  border: none;
  color: #888;
  font-size: 1.2rem;
  cursor: pointer;
  border-radius: 50%;
  transition: all 0.5s ease;
}

.clear-search-btn:hover {
  color: white;
}
</style>
