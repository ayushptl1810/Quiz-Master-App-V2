<script>
import { ref, onMounted } from "vue";
import BarChartUser from "../charts/BarChartUser.vue";
import PieChart from "../charts/PieChart.vue";
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "QuizSummary",
  components: {
    BarChartUser,
    PieChart,
  },

  props: {
    quiz_id: {
      type: String,
      required: true,
    },
  },

  setup(props) {
    const quiz_data = ref([]);
    const loading = ref(true);
    const toast = useToast();

    const fetch_quiz_results = async () => {
      try {
        loading.value = true;
        const token = localStorage.getItem("token");

        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/quiz-summary/${props.quiz_id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        quiz_data.value = data.quiz_summary_data;
      } catch (err) {
        toast.error("Failed to fetch quiz data");
      } finally {
        loading.value = false;
      }
    };

    const convert_answer_number_to_letter = (num) => {
      if (num === 0) return "";
      return ["A", "B", "C", "D"][num - 1] || "";
    };

    onMounted(() => {
      fetch_quiz_results();
    });

    return {
      quiz_data,
      loading,
      fetch_quiz_results,
      convert_answer_number_to_letter,
    };
  },
};
</script>

<template>
  <div class="quiz-summary-content">
    <div class="quiz-summary-header">
      <h1 class="quiz-summary-title">Quiz Summary</h1>
      <button class="back-btn" @click="$router.push('/dashboard')">
        ← Back to Dashboard
      </button>
    </div>
    <div v-if="loading" class="loading">Loading quiz data...</div>
    <div v-else-if="quiz_data.length === 0" class="no-data">
      No quiz data available
    </div>

    <div v-else class="charts-container">
      <BarChartUser :quiz_data="quiz_data" />
      <PieChart :quiz_data="quiz_data" />
    </div>

    <div class="quiz-questions-container">
      <h2 class="quiz-questions-title">Quiz Questions</h2>
      <div class="quiz-questions-list">
        <div
          class="quiz-question"
          v-for="question in quiz_data"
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
              {{ convert_answer_number_to_letter(question.user_answer) }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.quiz-summary-content {
  min-height: 100vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1rem 4rem 1rem;
}

.quiz-summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.back-btn {
  background: #e0e7ff;
  color: #2563eb;
  border: none;
  border-radius: 0.7rem;
  padding: 0.7rem 1.5rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.back-btn:hover {
  background: #c7d2fe;
}

.quiz-summary-title {
  text-align: center;
  font-size: 2.5rem;
  font-weight: 700;
  color: #ffffff;
}

.charts-container {
  display: flex;
  gap: 2rem;
  justify-content: center;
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
  margin: auto;
}

.quiz-question {
  padding: 1.2rem 1.5rem;
  border-radius: 1rem;
  background: #1e293b;
  color: #fff;
}

.question-correct {
  background: #e6faed;
  color: #15803d;
  border: 1.5px solid #22c55e;
}

.question-incorrect {
  background: #fee2e2;
  color: #b91c1c;
  border: 1.5px solid #ef4444;
}

.question-skipped {
  background: #fef9c3;
  color: #b45309;
  border: 1.5px solid #fde68a;
}

.quiz-question-title {
  font-size: 1.2rem;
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
