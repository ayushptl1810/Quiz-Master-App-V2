<script>
import { ref, onMounted } from "vue";
import LineChart from "../charts/LineChart.vue";
import RadarChartUser from "../charts/RadarChartUser.vue";
import StackedBarChart from "../charts/StackedBarChart.vue";
import axios from "axios";

export default {
  name: "StudentSummary",
  components: {
    LineChart,
    RadarChartUser,
    StackedBarChart,
  },

  setup() {
    const token = ref(localStorage.getItem("token") || "");
    const past_quiz_data = ref([]);

    const fetch_completed_quizzes = async () => {
      const { data } = await axios.get(
        `${import.meta.env.VITE_API_URL}/completed-quizzes`,
        {
          headers: {
            Authorization: `Bearer ${token.value}`,
          },
        }
      );
      past_quiz_data.value = data.completed_quizzes;
      return past_quiz_data.value;
    };

    onMounted(async () => {
      await fetch_completed_quizzes();
    });

    return {
      token,
      past_quiz_data,
      fetch_completed_quizzes,
    };
  },
};
</script>

<template>
  <LineChart :token="token" />
  <div class="row">
    <div class="col-md-6">
      <RadarChartUser :token="token" />
    </div>
    <div class="col-md-6">
      <StackedBarChart :token="token" />
    </div>
  </div>

  <div class="table-container">
    <div class="table-wrapper">
      <table class="data-table caption-top">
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
          <tr v-for="quiz in past_quiz_data" :key="quiz.id">
            <td scope="row">{{ quiz.attempt_date }}</td>
            <td>{{ quiz.subject }}</td>
            <td>{{ quiz.chapter }}</td>
            <td>{{ quiz.total_score_percentage }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.caption-text {
  font-size: 3rem;
  font-weight: 700;
  color: #fff;
  margin-block: 1rem;
  text-align: center;
}
</style>
