<script>
export default {
  name: "quizComponent",
  props: ["quizId"],
  data() {
    return {
      questionList: [],
      isLoading: false,
      currentQuestionIndex: 0,
      selectedAnswer: null,
      selectedOptions: {},
      time_taken: 0,
      timer: null,
      time_per_question: [],
      timeLeft: 0, // in seconds
      quizDuration: 0, // in seconds
      questionStartTime: null,
    };
  },
  computed: {
    progressPercent() {
      return ((this.currentQuestionIndex + 1) / this.questionList.length) * 100;
    },
    progressText() {
      return `STEP ${this.currentQuestionIndex + 1} OUT OF ${
        this.questionList.length
      }`;
    },
    formattedTime() {
      const min = String(Math.floor(this.timeLeft / 60)).padStart(2, "0");
      const sec = String(this.timeLeft % 60).padStart(2, "0");
      return `${min}:${sec}`;
    },
  },
  methods: {
    async fetchQuiz() {
      this.isLoading = true;
      const quizId = this.quizId || this.$route.params.quizId;
      const response = await fetch(`http://127.0.0.1:5000/quiz/${quizId}`, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
      });
      if (!response.ok) {
        this.isLoading = false;
        throw new Error("Failed to fetch quiz data");
      }
      const data = await response.json();
      this.questionList = data.question_list;
      this.currentQuestionIndex = 0;
      this.selectedAnswer =
        this.selectedOptions[this.currentQuestionIndex]?.answer || null;
      // Set timer from backend (in minutes)
      this.quizDuration = (data.time_duration || 10) * 60; // fallback 10 min
      this.timeLeft = this.quizDuration;
      // Initialize time_per_question with zeros
      this.time_per_question = Array(this.questionList.length).fill(0);
      this.questionStartTime = Date.now(); // <-- start timer for first question
      this.isLoading = false;
    },
    selectOption(option) {
      // Find the letter for this option
      const options = this.questionList[this.currentQuestionIndex].options;
      const optionIndex = options.indexOf(option);
      const letter = ["A", "B", "C", "D"][optionIndex];
      this.selectedAnswer = letter;
      this.selectedOptions[this.currentQuestionIndex] = {
        answer: letter,
      };
    },
    prevQuestion() {
      // Record time spent on current question
      const now = Date.now();
      if (this.questionStartTime) {
        const secondsSpent = Math.floor((now - this.questionStartTime) / 1000);
        this.time_per_question[this.currentQuestionIndex] += secondsSpent;
      }
      if (this.currentQuestionIndex > 0) {
        this.currentQuestionIndex--;
        this.selectedAnswer =
          this.selectedOptions[this.currentQuestionIndex]?.answer || null;
        this.questionStartTime = Date.now(); // reset timer for new question
      }
    },
    async nextOrSubmit() {
      const now = Date.now();
      if (this.questionStartTime) {
        const secondsSpent = Math.floor((now - this.questionStartTime) / 1000);
        this.time_per_question[this.currentQuestionIndex] += secondsSpent;
      }
      // Save answer if selected
      if (this.selectedAnswer) {
        this.selectedOptions[this.currentQuestionIndex] = {
          answer: this.selectedAnswer,
        };
      }
      if (this.currentQuestionIndex < this.questionList.length - 1) {
        this.currentQuestionIndex++;
        this.selectedAnswer =
          this.selectedOptions[this.currentQuestionIndex]?.answer || null;
        this.questionStartTime = Date.now(); // reset timer for new question
      } else {
        this.stopTimer();
        const quizId = this.quizId || this.$route.params.quizId;

        const answerToNumber = (answer) => {
          if (!answer) return 0;
          const map = { A: 1, B: 2, C: 3, D: 4 };
          return map[answer] || 0;
        };

        const answers = this.questionList.map((q, idx) => ({
          question_id: q.id,
          selected_answer: answerToNumber(this.selectedOptions[idx]?.answer),
          time_taken: this.time_per_question[idx] || 0,
        }));

        try {
          await fetch("http://127.0.0.1:5000/quiz-submit", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${localStorage.getItem("token")}`,
            },
            body: JSON.stringify({
              quiz_id: quizId,
              answers,
            }),
          });
        } catch (e) {
          // Optionally handle error
          console.error("Failed to submit quiz:", e);
        }

        this.$router.push(`/quiz-summary/${quizId}`);
      }
    },
    goToQuestion(index) {
      // Record time spent on current question
      const now = Date.now();
      if (this.questionStartTime) {
        const secondsSpent = Math.floor((now - this.questionStartTime) / 1000);
        this.time_per_question[this.currentQuestionIndex] += secondsSpent;
      }
      this.currentQuestionIndex = index;
      this.selectedAnswer = this.selectedOptions[index]?.answer || null;
      this.questionStartTime = Date.now(); // reset timer for new question
    },
    isCompleted(index) {
      return !!this.selectedOptions[index]?.answer;
    },
    startTimer() {
      if (this.timer) clearInterval(this.timer);
      this.timer = setInterval(() => {
        if (this.timeLeft > 0) {
          this.timeLeft--;
        } else {
          this.stopTimer();
          // Auto-submit or lock quiz
          alert("Time's up! Quiz will be submitted.");
          this.nextOrSubmit();
        }
      }, 1000);
    },
    stopTimer() {
      if (this.timer) clearInterval(this.timer);
    },
    getOptionLetter(index) {
      return ["A", "B", "C", "D"][index];
    },
  },
  mounted() {
    this.fetchQuiz().then(() => {
      this.startTimer();
    });
  },
  beforeUnmount() {
    this.stopTimer();
  },
};
</script>

<template>
  <div class="quiz-layout">
    <!-- Question List Sidebar -->
    <div class="quiz-sidebar">
      <h2 class="sidebar-title">Questions</h2>
      <div class="question-list">
        <button
          v-for="(question, index) in questionList"
          :key="index"
          class="question-item"
          :class="{
            current: currentQuestionIndex === index,
            completed: isCompleted(index),
          }"
          @click="goToQuestion(index)"
        >
          <span class="question-number">{{ index + 1 }}</span>
          <span class="question-status">
            <svg
              v-if="isCompleted(index)"
              width="16"
              height="16"
              viewBox="0 0 20 20"
              fill="none"
            >
              <path
                d="M5 10.5L9 14.5L15 7.5"
                stroke="#22c55e"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </span>
        </button>
      </div>
    </div>

    <!-- Quiz Content -->
    <div class="quiz-modern-container">
      <!-- Timer at the top -->
      <div class="quiz-timer-top">
        <span class="quiz-timer-label">Time Left</span>
        <span class="quiz-timer-value">{{ formattedTime }}</span>
      </div>

      <!-- Progress Bar -->
      <div class="quiz-progress-bar">
        <div
          class="quiz-progress-bar-fill"
          :style="{ width: progressPercent + '%' }"
        ></div>
      </div>
      <template v-if="questionList.length > 0">
        <h1 class="quiz-question">
          {{ questionList[currentQuestionIndex].question_statement }}
        </h1>
        <div class="quiz-options-list">
          <button
            v-for="(option, i) in questionList[currentQuestionIndex].options"
            :key="option"
            class="quiz-option"
            :class="{
              selected:
                selectedOptions[currentQuestionIndex]?.answer ===
                getOptionLetter(i),
            }"
            @click="selectOption(option)"
          >
            <span class="quiz-option-label">{{ option }}</span>
            <span
              v-if="
                selectedOptions[currentQuestionIndex]?.answer ===
                getOptionLetter(i)
              "
            >
              <svg width="22" height="22" viewBox="0 0 20 20" fill="none">
                <path
                  d="M5 10.5L9 14.5L15 7.5"
                  stroke="#22c55e"
                  stroke-width="2.5"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </span>
          </button>
        </div>
        <div class="quiz-nav-row">
          <button
            class="quiz-nav-btn"
            :disabled="currentQuestionIndex === 0"
            @click="prevQuestion"
          >
            Back
          </button>
          <button class="quiz-nav-btn" @click="nextOrSubmit">
            {{
              currentQuestionIndex === questionList.length - 1
                ? "Submit"
                : "Next"
            }}
          </button>
        </div>
      </template>
      <template v-else>
        <h2 style="margin-top: 2rem; color: #64748b">No questions found.</h2>
      </template>
    </div>
  </div>
</template>

<style scoped>
.quiz-layout {
  display: flex;
  gap: 2rem;
  height: 100vh;
  padding: 1rem;
  width: 100%;
}

.quiz-sidebar {
  background: linear-gradient(to bottom, #010814, #051437, #08184d);
  color: white;
  width: 300px;
  padding: 2rem;
  border-radius: 1rem;
  box-shadow: 0 4px 32px 0 rgba(30, 41, 59, 0.08);
  flex-shrink: 0;
}

.sidebar-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ffffff;
  margin-bottom: 2rem;
  text-align: center;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.question-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.2rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.8rem;
  color: #ffffff;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 1rem;
  font-weight: 500;
}

.question-item:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.question-item.current {
  background: rgba(99, 102, 241, 0.2);
  border-color: #6366f1;
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.3);
}

.question-item.completed {
  background: rgba(34, 197, 94, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
}

.question-number {
  font-weight: 600;
}

.question-status {
  display: flex;
  align-items: center;
  justify-content: center;
}

.quiz-modern-container {
  flex: 1;
  min-width: 0;
  background: linear-gradient(to bottom, #0e2a5c, #123b7a);
  border: 1px solid #183d75;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3.5rem 2rem 2.5rem 2rem;
  border-radius: 1.5rem;
  box-shadow: 0 4px 32px 0 rgba(30, 41, 59, 0.08);
  position: relative;
}

.quiz-nav-row {
  width: 100%;
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.quiz-timer-top {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(4px);
  border-radius: 0.7rem;
  padding: 0.5rem 1.2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  box-shadow: 0 2px 8px 0 rgba(99, 102, 241, 0.07);
  margin-bottom: 2rem;
}

.quiz-timer-label {
  font-size: 0.95rem;
  color: #6366f1;
  margin-bottom: 0.1rem;
  font-weight: 500;
  letter-spacing: 0.5px;
}

.quiz-timer-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 1px;
}

.quiz-progress-bar {
  width: 100%;
  height: 6px;
  background: #e0e7ff;
  border-radius: 3.5px;
  margin-bottom: 2.5rem;
  overflow: hidden;
}

.quiz-progress-bar-fill {
  height: 6px;
  background: linear-gradient(to right, #5e6bff, #8ab4ff);
  border-radius: 3.5px;
  transition: width 0.3s;
}

.quiz-question {
  font-size: 2rem;
  font-weight: 700;
  color: #ffffff;
  text-align: center;
  margin-bottom: 1.2rem;
  margin-top: 0;
}

.quiz-subtext {
  color: #64748b;
  text-align: center;
  margin-bottom: 2.2rem;
  font-size: 1.1rem;
}

.quiz-options-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
  margin-bottom: 2.5rem;
}

.quiz-option {
  width: 100%;
  background: #1e2e5a;
  border: 2px solid #e0e7ff;
  border-radius: 1.2rem;
  padding: 1.1rem 1.5rem;
  font-size: 1.15rem;
  color: #ffffff;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  transition: border 0.2s, box-shadow 0.2s, background 0.2s;
  outline: none;
  box-shadow: 0 2px 8px 0 rgba(99, 102, 241, 0.04);
}

.quiz-option.selected,
.quiz-option:focus,
.quiz-option:hover {
  border-color: #6366f1;
  background: #314c94;
}

.quiz-nav-btn {
  min-width: 120px;
  padding: 0.9rem 2.2rem;
  border-radius: 0.9rem;
  font-size: 1.1rem;
  font-weight: 600;
  border: none;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  background: #6366f1;
  color: #fff;
}

.quiz-nav-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
