<script>
import { ref } from "vue";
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
    const authToken = ref(localStorage.getItem("token") || "");
    const pastQuizData = ref([]);

    const fetchPastQuizData = async () => {
      const { data } = await axios.get(
        "http://127.0.0.1:5000/completed-quizzes",
        {
          headers: {
            Authorization: `Bearer ${authToken.value}`,
          },
        }
      );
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
  <LineChart :authToken="authToken" />
  <div class="row">
    <div class="col-md-6">
      <RadarChartUser :authToken="authToken" />
    </div>
    <div class="col-md-6">
      <StackedBarChart :authToken="authToken" />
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
          <tr v-for="quiz in pastQuizData" :key="quiz.id">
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
