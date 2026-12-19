<script>
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "quiz_list",
  props: {
    is_completed: {
      type: Boolean,
      default: false,
    },
  },

  data() {
    return {
      quizzes: [],
      filtered_quizzes: [],
      loading: false,
      error: null,
      current_page: 1,
      cards_per_page: 6,
      flipped_cards: new Set(),
      active_filters: null,
      search_query: "",
      toast: useToast(),
    };
  },

  computed: {
    find_total_pages_func() {
      return Math.ceil(this.filtered_quizzes.length / this.cards_per_page);
    },

    get_paginated_quizzes_func() {
      const start = (this.current_page - 1) * this.cards_per_page;
      const end = start + this.cards_per_page;
      return this.filtered_quizzes.slice(start, end);
    },

    page_numbers() {
      const pages = [];
      const max_visible_pages = 5;

      if (this.find_total_pages_func <= max_visible_pages) {
        for (let i = 1; i <= this.find_total_pages_func; i++) {
          pages.push(i);
        }
      } else {
        if (this.current_page <= 3) {
          for (let i = 1; i <= 4; i++) {
            pages.push(i);
          }
          pages.push("...");
          pages.push(this.find_total_pages_func);
        } else if (this.current_page >= this.find_total_pages_func - 2) {
          pages.push(1);
          pages.push("...");
          for (
            let i = this.find_total_pages_func - 3;
            i <= this.find_total_pages_func;
            i++
          ) {
            pages.push(i);
          }
        } else {
          pages.push(1);
          pages.push("...");
          for (let i = this.current_page - 1; i <= this.current_page + 1; i++) {
            pages.push(i);
          }

          pages.push("...");
          pages.push(this.find_total_pages_func);
        }
      }
      return pages;
    },
  },

  methods: {
    async fetch_quiz_func() {
      this.loading = true;
      try {
        const token = localStorage.getItem("token");
        if (this.is_completed) {
          const { data } = await axios.get(
            `${import.meta.env.VITE_API_URL}/completed-quizzes`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );

          this.quizzes = data.completed_quizzes.map((quiz) => ({
            id: quiz.id,
            subject_name: quiz.subject,
            chapter_name: quiz.chapter,
            duration: quiz.duration,
            question_count: quiz.question_count,
            date_assigned: new Date(quiz.attempt_date).toLocaleDateString(),
            original_date: new Date(quiz.attempt_date),
            score: quiz.total_score_percentage,
            remarks: quiz.remarks,
          }));
        } else {
          const { data } = await axios.get(`${import.meta.env.VITE_API_URL}/quiz-data`, {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          });

          this.quizzes = data.quizzes.map((quiz) => ({
            id: quiz.id,
            subject_name: quiz.subject_name,
            chapter_name: quiz.chapter_name,
            chapter_description: quiz.chapter_description,
            question_count: quiz.question_count,
            duration: quiz.time_duration,
            date_assigned: new Date(quiz.date_of_quiz).toLocaleDateString(),
            original_date: new Date(quiz.date_of_quiz),
          }));
        }

        this.filtered_quizzes = [...this.quizzes];
      } catch (err) {
        this.toast.error("Failed to fetch quizzes");
      } finally {
        this.loading = false;
      }
    },

    apply_filters(filters) {
      this.active_filters = filters;
      this.apply_filters_func();
    },

    reset_filters() {
      this.active_filters = null;
      this.search_query = "";
      this.apply_filters_func();
    },

    go_to_page(page) {
      if (page !== "..." && page >= 1 && page <= this.find_total_pages_func) {
        this.current_page = page;
        this.flipped_cards.clear();
      }
    },

    go_to_next_page() {
      if (this.current_page < this.find_total_pages_func) {
        this.current_page++;
        this.flipped_cards.clear();
      }
    },

    go_to_prev_page() {
      if (this.current_page > 1) {
        this.current_page--;
        this.flipped_cards.clear();
      }
    },

    toggle_flip(quizIndex) {
      if (this.flipped_cards.has(quizIndex)) {
        this.flipped_cards.delete(quizIndex);
      } else {
        this.flipped_cards.add(quizIndex);
      }
    },

    search_filter_func(query) {
      this.search_query = query;
      this.current_page = 1;
      this.flipped_cards.clear();
      this.apply_filters_func();
    },

    clear_filter_func() {
      this.search_query = "";
      this.current_page = 1;
      this.flipped_cards.clear();
      this.apply_filters_func();
    },

    apply_filters_func() {
      let filtered = [...this.quizzes];
      if (this.search_query.trim()) {
        const query = this.search_query.toLowerCase().trim();
        filtered = filtered.filter(
          (quiz) =>
            quiz.subject_name.toLowerCase().includes(query) ||
            quiz.chapter_name.toLowerCase().includes(query)
        );
      }

      if (this.active_filters) {
        filtered = filtered.filter((quiz) => {
          if (
            this.active_filters.question_count.min !== null &&
            quiz.question_count < this.active_filters.question_count.min
          ) {
            return false;
          }

          if (
            this.active_filters.question_count.max !== null &&
            quiz.question_count > this.active_filters.question_count.max
          ) {
            return false;
          }

          if (
            this.active_filters.duration.min !== null &&
            quiz.duration < this.active_filters.duration.min
          ) {
            return false;
          }

          if (
            this.active_filters.duration.max !== null &&
            quiz.duration > this.active_filters.duration.max
          ) {
            return false;
          }

          if (this.active_filters.date_range.start) {
            const start_date = new Date(this.active_filters.date_range.start);
            if (quiz.original_date < start_date) {
              return false;
            }
          }

          if (this.active_filters.date_range.end) {
            const end_date = new Date(this.active_filters.date_range.end);
            if (quiz.original_date > end_date) {
              return false;
            }
          }
          return true;
        });
      }
      this.filtered_quizzes = filtered;
    },

    start_quiz(quiz_id) {
      this.$router.push(`/quiz/${quiz_id}`);
    },

    review_quiz(quiz_id) {
      this.$router.push(`/quiz-summary/${quiz_id}`);
    },
  },

  mounted() {
    this.fetch_quiz_func();
  },
};
</script>

<template>
  <div class="quiz-list">
    <div v-if="loading" class="loading">Loading quizzes...</div>
    <div v-else-if="quizzes.length === 0" class="no-quizzes">
      No {{ is_completed ? "completed" : "assigned" }} quizzes available
    </div>

    <div v-else class="quiz-flex">
      <div
        v-for="(quiz, index) in get_paginated_quizzes_func"
        :key="index"
        class="quiz-item"
        :class="{ flipped: flipped_cards.has(index) }"
        @click="toggle_flip(index)"
      >
        <div class="quiz-card-inner">
          <div class="quiz-card-front">
            <h2>{{ quiz.subject_name }} - {{ quiz.chapter_name }}</h2>
            <div v-if="!is_completed" class="quiz-details">
              <p><strong>Questions:</strong> {{ quiz.question_count }}</p>
              <p><strong>Duration:</strong> {{ quiz.duration }} minutes</p>
              <p><strong>Assigned:</strong> {{ quiz.date_assigned }}</p>
            </div>
            <div v-if="is_completed" class="quiz-details">
              <p><strong>Total Questions:</strong> {{ quiz.question_count }}</p>
              <p><strong>Time taken:</strong> {{ quiz.duration }} minutes</p>
              <p><strong>Attempted on:</strong> {{ quiz.date_assigned }}</p>
              <div class="progress">
                <div
                  class="progress-bar bg-success"
                  role="progressbar"
                  :aria-valuenow="quiz.score"
                  aria-valuemin="0"
                  aria-valuemax="100"
                  :style="{ width: quiz.score + '%' }"
                >
                  {{ quiz.score }}%
                </div>
              </div>
            </div>
          </div>

          <div class="quiz-card-back">
            <h2>{{ quiz.subject_name }} - {{ quiz.chapter_name }}</h2>
            <div class="quiz-details">
              <p v-if="!is_completed">
                <strong>Chapter Description:</strong>
                {{ quiz.chapter_description }}
              </p>
              <button
                v-if="!is_completed"
                class="back-btn"
                @click="start_quiz(quiz.id)"
              >
                Start Quiz
              </button>
              <p v-if="is_completed">
                <strong>Remarks:</strong> {{ quiz.remarks }}
              </p>
              <button
                v-if="is_completed"
                class="back-btn"
                @click="review_quiz(quiz.id)"
              >
                Review Quiz
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="pagination-container">
      <div v-if="find_total_pages_func > 1" class="pagination">
        <button
          @click="go_to_prev_page"
          :disabled="current_page === 1"
          class="pagination-btn"
          :class="{ disabled: current_page === 1 }"
        >
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M15 18L9 12L15 6"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
          Previous
        </button>

        <div class="page-numbers">
          <button
            v-for="page in page_numbers"
            :key="page"
            @click="go_to_page(page)"
            class="page-btn"
            :class="{
              active: page === current_page,
              dots: page === '...',
            }"
            :disabled="page === '...'"
          >
            {{ page }}
          </button>
        </div>

        <button
          @click="go_to_next_page"
          :disabled="current_page === find_total_pages_func"
          class="pagination-btn"
          :class="{ disabled: current_page === find_total_pages_func }"
        >
          Next
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M9 18L15 12L9 6"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </button>
      </div>

      <div class="page-info">
        Showing {{ (current_page - 1) * cards_per_page + 1 }} to
        {{ Math.min(current_page * cards_per_page, quizzes.length) }} of
        {{ quizzes.length }} quizzes
      </div>
    </div>
  </div>
</template>

<style scoped>
.quiz-flex {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  padding-block: 1rem;
}

.quiz-item {
  width: 25vw;
  perspective: 1000px;
  cursor: pointer;
  height: 200px;

  h2 {
    font-size: 1.25rem;
    color: #fff;
  }
}

.quiz-card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  text-align: left;
  transition: transform 0.6s;
  transform-style: preserve-3d;
}

.quiz-item.flipped .quiz-card-inner {
  transform: rotateY(180deg);
}

.quiz-card-front,
.quiz-card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border-radius: 1rem;
  padding: 1.5rem;
  color: white;
}

.quiz-card-front:hover,
.quiz-card-back:hover {
  box-shadow: 0 0 5px 2px #a3c9f1, 0 0 10px 4px #6b9de8;
  transition: all 0.5s ease;
}

.quiz-card-back {
  transform: rotateY(180deg);
  display: flex;
  flex-direction: column;
  gap: 0.5px;
}

.quiz-details p {
  margin: 0.5rem 0;
  font-size: 1rem;
  color: #ccc;
}

.back-btn {
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  margin-right: 20px;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
}

.pagination-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
}

.pagination-btn:hover:not(.disabled) {
  background: rgba(255, 255, 255, 0.2);
}

.pagination-btn.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  gap: 0.5rem;
}

.page-btn {
  padding: 0.5rem 0.75rem;
  min-width: 2.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;

  &.active {
    background: #020202;
    border-color: #020202;
  }

  &.dots {
    cursor: default;
    background: transparent;
    border: none;
  }
}

.page-btn:hover:not(.dots) {
  background: rgba(255, 255, 255, 0.2);
}

.page-info {
  text-align: center;
  color: #ccc;
  margin-bottom: 1rem;
}
</style>
