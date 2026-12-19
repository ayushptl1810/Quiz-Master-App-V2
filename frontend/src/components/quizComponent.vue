<script>
import axios from "axios";
import { useToast } from "vue-toastification";
export default {
  name: "quizComponent",
  props: ["quiz_id"],

  data() {
    return {
      questions: [],
      loading: false,
      current_question: 0,
      selected_answer: null,
      user_answers_dict: {},
      time_taken: 0,
      timer: null,
      time_per_question: [],
      time_left: 0,
      quiz_duration: 0,
      question_timer: null,
      toast: useToast(),
    };
  },

  computed: {
    progress_percent() {
      return ((this.current_question + 1) / this.questions.length) * 100;
    },

    formatted_time() {
      const min = String(Math.floor(this.time_left / 60)).padStart(2, "0");
      const sec = String(this.time_left % 60).padStart(2, "0");
      return `${min}:${sec}`;
    },
  },

  methods: {
    async fetch_quiz_func() {
      const quiz_id = this.quiz_id || this.$route.params.quiz_id;
      const token = localStorage.getItem("token");

      this.loading = true;
      try {
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/quiz/${quiz_id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        this.questions = data.question_list;
        this.current_question = 0;
        this.selected_answer =
          this.user_answers_dict[this.current_question]?.answer || null;

        this.quiz_duration = (data.time_duration || 10) * 60;
        this.time_left = this.quiz_duration;

        this.time_per_question = Array(this.questions.length).fill(0);
        this.question_timer = Date.now();
        this.loading = false;
      } catch (error) {
        this.toast.error("Failed to fetch quiz");
      }
    },

    async go_to_next_or_submit() {
      const now = Date.now();
      if (this.question_timer) {
        const secondsSpent = Math.floor((now - this.question_timer) / 1000);
        this.time_per_question[this.current_question] += secondsSpent;
      }

      if (this.selected_answer) {
        this.user_answers_dict[this.current_question] = {
          answer: this.selected_answer,
        };
      }

      if (this.current_question < this.questions.length - 1) {
        this.current_question++;
        this.selected_answer =
          this.user_answers_dict[this.current_question]?.answer || null;

        this.question_timer = Date.now();
      } else {
        this.stop_timer();
        const quiz_id = this.quiz_id || this.$route.params.quiz_id;

        const answerToNumber = (answer) => {
          if (!answer) return 0;
          const map = { A: 1, B: 2, C: 3, D: 4 };
          return map[answer] || 0;
        };

        const answers = this.questions.map((q, idx) => ({
          question_id: q.id,
          selected_answer: answerToNumber(this.user_answers_dict[idx]?.answer),
          time_taken: this.time_per_question[idx] || 0,
        }));

        try {
          await axios.post(
            `${import.meta.env.VITE_API_URL}/quiz-submit`,
            {
              quiz_id: quiz_id,
              answers,
            },
            {
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${localStorage.getItem("token")}`,
              },
            }
          );

          this.toast.success("Quiz submitted successfully");
          this.$router.push(`/quiz-summary/${quiz_id}`);
        } catch (e) {
          this.toast.error("Failed to submit quiz");
        }
      }
    },

    select_option_func(option) {
      const options = this.questions[this.current_question].options;
      const optionIndex = options.indexOf(option);
      const letter = ["A", "B", "C", "D"][optionIndex];

      this.selected_answer = letter;
      this.user_answers_dict[this.current_question] = {
        answer: letter,
      };
    },

    go_to_prev_question() {
      const now = Date.now();

      if (this.question_timer) {
        const secondsSpent = Math.floor((now - this.question_timer) / 1000);
        this.time_per_question[this.current_question] += secondsSpent;
      }

      if (this.current_question > 0) {
        this.current_question--;
        this.selected_answer =
          this.user_answers_dict[this.current_question]?.answer || null;
        this.question_timer = Date.now();
      }
    },

    go_to_question(index) {
      const now = Date.now();

      if (this.question_timer) {
        const secondsSpent = Math.floor((now - this.question_timer) / 1000);
        this.time_per_question[this.current_question] += secondsSpent;
      }

      this.current_question = index;
      this.selected_answer = this.user_answers_dict[index]?.answer || null;
      this.question_timer = Date.now();
    },

    is_completed(index) {
      return !!this.user_answers_dict[index]?.answer;
    },

    start_timer() {
      if (this.timer) clearInterval(this.timer);
      this.timer = setInterval(() => {
        if (this.time_left > 0) {
          this.time_left--;
        } else {
          this.stop_timer();
          this.toast.error("Time's up! Quiz will be submitted.");
          this.go_to_next_or_submit();
        }
      }, 1000);
    },

    stop_timer() {
      if (this.timer) clearInterval(this.timer);
    },

    get_option_letter(index) {
      return ["A", "B", "C", "D"][index];
    },
  },

  mounted() {
    this.fetch_quiz_func().then(() => {
      this.start_timer();
    });
  },

  beforeUnmount() {
    this.stop_timer();
  },
};
</script>

<template>
  <div class="quiz-layout">
    <div class="quiz-sidebar">
      <h2 class="sidebar-title">Questions</h2>
      <div class="question-list">
        <button
          v-for="(question, index) in questions"
          :key="index"
          class="question-item"
          :class="{
            current: current_question === index,
            completed: is_completed(index),
          }"
          @click="go_to_question(index)"
        >
          <span>{{ index + 1 }}</span>
          <span>
            <svg
              v-if="is_completed(index)"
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

    <div class="quiz-container">
      <div class="quiz-timer">
        <span class="quiz-timer-label">Time Left</span>
        <span class="quiz-timer-value">{{ formatted_time }}</span>
      </div>

      <div class="quiz-progress-bar">
        <div
          class="quiz-progress-bar-fill"
          :style="{ width: progress_percent + '%' }"
        ></div>
      </div>

      <div v-if="questions.length > 0">
        <h1 class="quiz-question">
          {{ questions[current_question].question_statement }}
        </h1>
        <div class="quiz-options-list">
          <button
            v-for="(option, i) in questions[current_question].options"
            :key="option"
            class="quiz-option"
            :class="{
              selected:
                user_answers_dict[current_question]?.answer ===
                get_option_letter(i),
            }"
            @click="select_option_func(option)"
          >
            <span class="quiz-option-label">{{ option }}</span>
            <span
              v-if="
                user_answers_dict[current_question]?.answer ===
                get_option_letter(i)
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
            :disabled="current_question === 0"
            @click="go_to_prev_question"
          >
            Back
          </button>
          <button class="quiz-nav-btn" @click="go_to_next_or_submit">
            {{ current_question === questions.length - 1 ? "Submit" : "Next" }}
          </button>
        </div>
      </div>
      <div v-else>
        <h2 style="margin-top: 2rem; color: #64748b">No questions found.</h2>
      </div>
    </div>
  </div>
</template>

<style scoped>
.quiz-layout {
  display: flex;
  height: 100vh;
  width: 100%;
}

.quiz-sidebar {
  background: linear-gradient(to bottom, #010814, #051437, #08184d);
  width: 300px;
  font-weight: 700;
  padding: 2rem;
  box-shadow: 0 4px 32px 0 rgba(30, 41, 59, 0.08);
}

.sidebar-title {
  font-size: 1.5rem;
  color: #c7d2fe;
  margin-bottom: 2rem;
  text-align: center;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.question-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  color: #c7d2fe;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 1rem;
  font-weight: 500;

  &.current {
    background: rgba(99, 102, 241, 0.2);
    border-color: #6366f1;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.3);
  }

  &.completed {
    background: rgba(34, 197, 94, 0.1);
    border-color: rgba(34, 197, 94, 0.3);
  }
}

.question-item:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.quiz-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2rem;
}

.quiz-nav-row {
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.quiz-timer {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 1rem;
  padding: 0.5rem 1.2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 2rem;
}

.quiz-timer-label {
  color: #6366f1;
  font-weight: 500;
}

.quiz-timer-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #ffffff;
}

.quiz-progress-bar {
  width: 100%;
  height: 6px;
  background: #c7d2fe;
  border-radius: 3.5px;
  margin-bottom: 2.5rem;
  overflow: hidden;
}

.quiz-progress-bar-fill {
  height: 6px;
  background: linear-gradient(to right, #5e6bff, #8ab4ff);
  border-radius: 3.5px;
  transition: width 0.5s;
}

.quiz-question {
  font-size: 2rem;
  font-weight: 700;
  color: #c7d2fe;
  margin-bottom: 1.2rem;
  margin-top: 0;
}

.quiz-options-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2.5rem;
}

.quiz-option {
  width: 100%;
  background: #1e2e5a;
  border: 2px solid #c7d2fe;
  border-radius: 1.25rem;
  padding: 1.25rem;
  font-size: 1.25rem;
  color: #c7d2fe;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  transition: border 0.2s, background 0.2s;
}

.quiz-option.selected,
.quiz-option:focus,
.quiz-option:hover {
  border-color: #6366f1;
  background: #314c94;
}

.quiz-nav-btn {
  min-width: 120px;
  padding: 1rem 2rem;
  border-radius: 1rem;
  font-size: 1.25rem;
  font-weight: 600;
  border: none;
  cursor: pointer;
  background: #6366f1;
  color: #fff;
}

.quiz-nav-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
