<script>
import { ref, onMounted } from "vue";
import BarChart from "../charts/BarChart.vue";
import PieChart from "../charts/PieChart.vue";

export default {
  name: "QuizSummary",
  components: {
    BarChart,
    PieChart,
  },
  props: {
    quizId: {
      type: String,
      required: true,
    },
  },
  setup(props) {
    const authToken = ref(localStorage.getItem("token") || "");
    const quizData = ref([]);
    const loading = ref(true);
    const error = ref(null);

    const fetchQuizData = async () => {
      try {
        loading.value = true;
        error.value = null;

        const response = await fetch(
          `http://127.0.0.1:5000/quiz-summary/${props.quizId}`,
          {
            headers: {
              Authorization: `Bearer ${authToken.value}`,
            },
          }
        );

        if (!response.ok) {
          throw new Error("Failed to fetch quiz summary data");
        }

        const data = await response.json();
        quizData.value = data.quiz_summary_data;
        console.log("Quiz data received:", quizData.value);
      } catch (err) {
        error.value = err.message;
        console.error("Error fetching quiz data:", err);
      } finally {
        loading.value = false;
      }
    };

    onMounted(() => {
      fetchQuizData();
    });

    // Helper to map answer number to letter
    const answerNumberToLetter = (num) => {
      if (num === 0) return ""; // Show nothing for skipped
      return ["A", "B", "C", "D"][num - 1] || "";
    };

    return {
      authToken,
      quizData,
      loading,
      error,
      fetchQuizData,
      answerNumberToLetter,
    };
  },
};
</script>

<template>
  <div class="quiz-summary-flex">
    <div class="quiz-summary-content">
      <button class="back-dashboard-btn" @click="$router.push('/dashboard')">
        ← Back to Dashboard
      </button>
      <h1 class="quiz-summary-title">Quiz Summary</h1>

      <div v-if="loading" class="loading">Loading quiz data...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="quizData.length === 0" class="no-data">
        No quiz data available
      </div>

      <div v-else class="charts-container">
        <div class="chart-wrapper">
          <BarChart :quizData="quizData" />
        </div>
        <div class="chart-wrapper">
          <PieChart :quizData="quizData" />
        </div>
      </div>

      <div class="quiz-questions-container">
        <h2 class="quiz-questions-title">Quiz Questions</h2>
        <div class="quiz-questions-list">
          <div
            class="quiz-question"
            v-for="question in quizData"
            :key="question.id"
            :class="{
              'question-correct': question.is_correct === true,
              'question-incorrect': question.is_correct === false,
              'question-skipped': question.is_correct === null,
            }"
          >
            <h3 class="quiz-question-title">
              {{ question.question_statement }}
            </h3>
            <div class="quiz-question-answers">
              <p>
                <span class="quiz-question-answer-label">Correct Answer:</span>
                {{ question.correct_answer }}
              </p>
              <p>
                <span class="quiz-question-answer-label">Your Answer:</span>
                {{ answerNumberToLetter(question.user_answer) }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.quiz-summary-flex {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  overflow-y: auto;
  background: linear-gradient(to bottom, #0e2a5c, #123b7a);
}

.quiz-summary-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1rem 4rem 1rem;
}

.back-dashboard-btn {
  align-self: flex-start;
  margin-bottom: 1.5rem;
  background: #f3f4f6;
  color: #334155;
  border: none;
  border-radius: 0.7rem;
  padding: 0.7rem 1.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px 0 rgba(30, 41, 59, 0.08);
  transition: background 0.2s, color 0.2s;
}
.back-dashboard-btn:hover {
  background: #e0e7ef;
  color: #6366f1;
}

.quiz-summary-title {
  text-align: center;
  font-size: 2.5rem;
  font-weight: 700;
  color: #ffffff;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.charts-container {
  display: flex;
  gap: 2rem;
  justify-content: center;
  align-items: flex-start;
  flex-wrap: wrap;
}

.chart-wrapper {
  flex: 1;
  min-width: 400px;
  max-width: 600px;
}

.quiz-questions-container {
  margin-top: 3rem;
}

.quiz-questions-title {
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 1.5rem;
  color: #fff;
  text-align: center;
}

.quiz-questions-list {
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
  max-width: 900px;
  margin: 0 auto;
}

.quiz-question {
  padding: 1.2rem 1.5rem;
  border-radius: 1rem;
  background: #1e293b;
  color: #fff;
  box-shadow: 0 2px 8px 0 rgba(30, 41, 59, 0.08);
  transition: background 0.2s;
}

.question-correct {
  background: #e6faed !important;
  color: #15803d !important;
  border: 1.5px solid #22c55e;
}

.question-incorrect {
  background: #fee2e2 !important;
  color: #b91c1c !important;
  border: 1.5px solid #ef4444;
}

.question-skipped {
  background: #fef9c3 !important;
  color: #b45309 !important;
  border: 1.5px solid #fde68a;
}

.quiz-question-title {
  font-size: 1.1rem;
  font-weight: 500;
  margin: 0;
}

.quiz-question-answers {
  margin-top: 0.5rem;
  font-size: 1rem;

  p {
    margin-bottom: 0;
  }
}

.quiz-question-answer-label {
  font-weight: 600;
  margin-right: 0.5rem;
}
</style>
