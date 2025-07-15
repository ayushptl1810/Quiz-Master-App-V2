<script>
import axios from "axios";

export default {
  name: "quizList",
  props: {
    isCompleted: {
      type: Boolean,
      default: false,
    },
  },

  data() {
    return {
      quizzes: [],
      filteredQuizzes: [],
      loading: false,
      error: null,
      currentPage: 1,
      itemsPerPage: 6,
      flippedCards: new Set(),
      activeFilters: null,
      searchQuery: "",
    };
  },

  computed: {
    totalPages() {
      return Math.ceil(this.filteredQuizzes.length / this.itemsPerPage);
    },
    paginatedQuizzes() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      const end = start + this.itemsPerPage;
      return this.filteredQuizzes.slice(start, end);
    },
    pageNumbers() {
      const pages = [];
      const maxVisiblePages = 5;

      if (this.totalPages <= maxVisiblePages) {
        // Show all pages if total is 5 or less
        for (let i = 1; i <= this.totalPages; i++) {
          pages.push(i);
        }
      } else {
        // Show first 3, current page, and last 2
        if (this.currentPage <= 3) {
          for (let i = 1; i <= 4; i++) {
            pages.push(i);
          }
          pages.push("...");
          pages.push(this.totalPages);
        } else if (this.currentPage >= this.totalPages - 2) {
          pages.push(1);
          pages.push("...");
          for (let i = this.totalPages - 3; i <= this.totalPages; i++) {
            pages.push(i);
          }
        } else {
          pages.push(1);
          pages.push("...");
          for (let i = this.currentPage - 1; i <= this.currentPage + 1; i++) {
            pages.push(i);
          }
          pages.push("...");
          pages.push(this.totalPages);
        }
      }

      return pages;
    },
  },

  methods: {
    async fetchQuizzes() {
      this.loading = true;
      try {
        const token = localStorage.getItem("token");
        if (this.isCompleted) {
          const response = await axios.get(
            "http://127.0.0.1:5000/completed-quizzes",
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
          this.quizzes = response.data.completed_quizzes.map((quiz) => ({
            id: quiz.id,
            subjectName: quiz.subject,
            chapterName: quiz.chapter,
            duration: quiz.duration,
            questionCount: quiz.question_count,
            dateAssigned: new Date(quiz.attempt_date).toLocaleDateString(),
            originalDate: new Date(quiz.attempt_date),
            score: quiz.total_score_percentage,
            remarks: quiz.remarks,
          }));
        } else {
          const response = await axios.get("http://127.0.0.1:5000/quiz-data", {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          });
          this.quizzes = response.data.quizzes.map((quiz) => ({
            id: quiz.id,
            subjectName: quiz.subject_name,
            chapterName: quiz.chapter_name,
            chapterDescription: quiz.chapter_description,
            questionCount: quiz.question_count,
            duration: quiz.time_duration,
            dateAssigned: new Date(quiz.date_of_quiz).toLocaleDateString(),
            originalDate: new Date(quiz.date_of_quiz),
          }));
        }
        this.filteredQuizzes = [...this.quizzes];
      } catch (err) {
        this.error = "Failed to fetch quizzes";
        console.error("Error fetching quizzes:", err);
      } finally {
        this.loading = false;
      }
    },
    applyFilters(filters) {
      this.activeFilters = filters;
      this.applyAllFilters();
    },
    resetFilters() {
      this.activeFilters = null;
      this.searchQuery = "";
      this.applyAllFilters();
    },
    goToPage(page) {
      if (page !== "..." && page >= 1 && page <= this.totalPages) {
        this.currentPage = page;
        this.flippedCards.clear();
      }
    },
    nextPage() {
      if (this.currentPage < this.totalPages) {
        this.currentPage++;
        this.flippedCards.clear();
      }
    },
    prevPage() {
      if (this.currentPage > 1) {
        this.currentPage--;
        this.flippedCards.clear();
      }
    },
    toggleFlip(quizIndex) {
      if (this.flippedCards.has(quizIndex)) {
        this.flippedCards.delete(quizIndex);
      } else {
        this.flippedCards.add(quizIndex);
      }
    },
    applySearch(query) {
      this.searchQuery = query;
      this.currentPage = 1;
      this.flippedCards.clear();
      this.applyAllFilters();
    },
    clearSearch() {
      this.searchQuery = "";
      this.currentPage = 1;
      this.flippedCards.clear();
      this.applyAllFilters();
    },
    applyAllFilters() {
      let filtered = [...this.quizzes];

      // Apply search filter
      if (this.searchQuery.trim()) {
        const query = this.searchQuery.toLowerCase().trim();
        filtered = filtered.filter(
          (quiz) =>
            quiz.subjectName.toLowerCase().includes(query) ||
            quiz.chapterName.toLowerCase().includes(query)
        );
      }

      // Apply other filters if they exist
      if (this.activeFilters) {
        filtered = filtered.filter((quiz) => {
          if (
            this.activeFilters.questionCount.min !== null &&
            quiz.questionCount < this.activeFilters.questionCount.min
          ) {
            return false;
          }
          if (
            this.activeFilters.questionCount.max !== null &&
            quiz.questionCount > this.activeFilters.questionCount.max
          ) {
            return false;
          }

          if (
            this.activeFilters.duration.min !== null &&
            quiz.duration < this.activeFilters.duration.min
          ) {
            return false;
          }
          if (
            this.activeFilters.duration.max !== null &&
            quiz.duration > this.activeFilters.duration.max
          ) {
            return false;
          }

          if (this.activeFilters.dateRange.start) {
            const startDate = new Date(this.activeFilters.dateRange.start);
            if (quiz.originalDate < startDate) {
              return false;
            }
          }
          if (this.activeFilters.dateRange.end) {
            const endDate = new Date(this.activeFilters.dateRange.end);
            if (quiz.originalDate > endDate) {
              return false;
            }
          }

          return true;
        });
      }

      this.filteredQuizzes = filtered;
    },
    startQuiz(quizId) {
      this.$router.push(`/quiz/${quizId}`);
    },
    reviewQuiz(quizId) {
      this.$router.push(`/quiz-summary/${quizId}`);
    },
  },
  mounted() {
    this.fetchQuizzes();
  },
};
</script>

<template>
  <div class="quiz-list">
    <div v-if="loading" class="loading">Loading quizzes...</div>
    <div v-else-if="quizzes.length === 0" class="no-quizzes">
      No {{ isCompleted ? "completed" : "assigned" }} quizzes available
    </div>

    <div v-else class="quiz-flex">
      <div
        v-for="(quiz, index) in paginatedQuizzes"
        :key="index"
        class="quiz-item"
        :class="{ flipped: flippedCards.has(index) }"
        @click="toggleFlip(index)"
      >
        <div class="quiz-card-inner">
          <!-- Front side -->
          <div class="quiz-card-front">
            <h2>{{ quiz.subjectName }} - {{ quiz.chapterName }}</h2>
            <div v-if="!isCompleted" class="quiz-details">
              <p><strong>Questions:</strong> {{ quiz.questionCount }}</p>
              <p><strong>Duration:</strong> {{ quiz.duration }} minutes</p>
              <p><strong>Assigned:</strong> {{ quiz.dateAssigned }}</p>
            </div>
            <div v-if="isCompleted" class="quiz-details">
              <p><strong>Total Questions:</strong> {{ quiz.questionCount }}</p>
              <p><strong>Time taken:</strong> {{ quiz.duration }} minutes</p>
              <p><strong>Attempted on:</strong> {{ quiz.dateAssigned }}</p>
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

          <!-- Back side -->
          <div class="quiz-card-back">
            <h2>{{ quiz.subjectName }} - {{ quiz.chapterName }}</h2>
            <div class="quiz-details">
              <p v-if="!isCompleted">
                <strong>Chapter Description:</strong>
                {{ quiz.chapterDescription }}
              </p>
              <button
                v-if="!isCompleted"
                class="back-btn"
                @click="startQuiz(quiz.id)"
              >
                Start Quiz
              </button>
              <p v-if="isCompleted">
                <strong>Remarks:</strong> {{ quiz.remarks }}
              </p>
              <button
                v-if="isCompleted"
                class="back-btn"
                @click="reviewQuiz(quiz.id)"
              >
                Review Quiz
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="pagination-container">
      <div v-if="totalPages > 1" class="pagination">
        <button
          @click="prevPage"
          :disabled="currentPage === 1"
          class="pagination-btn"
          :class="{ disabled: currentPage === 1 }"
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
            v-for="page in pageNumbers"
            :key="page"
            @click="goToPage(page)"
            class="page-btn"
            :class="{
              active: page === currentPage,
              ellipsis: page === '...',
            }"
            :disabled="page === '...'"
          >
            {{ page }}
          </button>
        </div>

        <button
          @click="nextPage"
          :disabled="currentPage === totalPages"
          class="pagination-btn"
          :class="{ disabled: currentPage === totalPages }"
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

      <!-- Page Info -->
      <div class="page-info">
        Showing {{ (currentPage - 1) * itemsPerPage + 1 }} to
        {{ Math.min(currentPage * itemsPerPage, quizzes.length) }} of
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
  -webkit-backface-visibility: hidden;
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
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

.quiz-item h2 {
  font-size: 1.25rem;
  color: #fff;
}

.quiz-details p {
  margin: 0.5rem 0;
  font-size: 0.9rem;
  color: #ccc;
}

.loading,
.error,
.no-quizzes {
  text-align: center;
  padding: 2rem;
  color: white;
}

.error {
  color: #ff6b6b;
}

.no-quizzes {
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
}

.page-btn:hover:not(.ellipsis) {
  background: rgba(255, 255, 255, 0.2);
}

.page-btn.active {
  background: #020202;
  border-color: #020202;
}

.page-btn.ellipsis {
  cursor: default;
  background: transparent;
  border: none;
}

.page-info {
  text-align: center;
  color: #ccc;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

@media (max-width: 768px) {
  .pagination {
    flex-direction: column;
    gap: 1rem;
  }

  .page-numbers {
    order: 2;
  }

  .pagination-btn {
    order: 1;
  }
}
</style>
