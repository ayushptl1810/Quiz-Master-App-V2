<script>
import { ref } from "vue";
import LineChart from "../charts/LineChart.vue";
import RadarChartUser from "../charts/RadarChartUser.vue";
import StackedBarChart from "../charts/StackedBarChart.vue";

export default {
  name: "StudentSummary",
  components: {
    LineChart,
    RadarChartUser,
    StackedBarChart,
  },
  setup() {
    const authToken = ref(localStorage.getItem("token") || "");
    const pastQuizData = ref([]);

    const fetchPastQuizData = async () => {
      const response = await fetch("http://127.0.0.1:5000/completed-quizzes", {
        headers: {
          Authorization: `Bearer ${authToken.value}`,
        },
      });

      if (!response.ok) {
        throw new Error("Failed to fetch past quiz data");
      }

      const data = await response.json();
      pastQuizData.value = data.completed_quizzes;
      return pastQuizData.value;
    };

    return {
      authToken,
      pastQuizData,
      fetchPastQuizData,
    };
  },

  mounted() {
    this.fetchPastQuizData();
  },
};
</script>

<template>
  <h1 class="h2 mt-3 mb-4 pb-2">Summary</h1>

  <LineChart :authToken="authToken" />
  <div class="row">
    <div class="col-md-6">
      <RadarChartUser :authToken="authToken" />
    </div>
    <div class="col-md-6">
      <StackedBarChart :authToken="authToken" />
    </div>
  </div>

  <div class="past-quiz">
    <table class="quiz-table caption-top">
      <caption class="caption-text">
        Past Quizzes
      </caption>
      <thead>
        <tr>
          <th scope="col">Date</th>
          <th scope="col">Subject</th>
          <th scope="col">Chapter</th>
          <th scope="col">Score</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="quiz in pastQuizData" :key="quiz.id">
          <td scope="row">{{ quiz.attempt_date }}</td>
          <td>{{ quiz.subject }}</td>
          <td>{{ quiz.chapter }}</td>
          <td>{{ quiz.total_score_percentage }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.past-quiz {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  padding: 1.5rem;
  margin-top: 2rem;
  position: relative;
}

.caption-text {
  font-size: 1.25rem;
  font-weight: 600;
  color: #fff;
  margin-bottom: 1rem;
  text-align: center;
}

.quiz-table {
  background: transparent;
  border: none;
  width: 100%;
  border-collapse: collapse;

  th,
  td {
    text-align: center;
    padding: 1rem 1.5rem;
    font-size: 1.05rem;
    color: #fff;
  }
  th {
    font-weight: 700;
    border-bottom: 2px solid rgba(255, 255, 255, 0.15);
  }
  tr:not(:last-child) td {
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  th:not(:last-child),
  td:not(:last-child) {
    border-right: 1px solid rgba(255, 255, 255, 0.1);
  }
}
</style>
