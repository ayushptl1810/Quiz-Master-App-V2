<script>
import quizSummary from "../components/quizSummary.vue";

export default {
  name: "quizSummaryPage",
  components: {
    quizSummary,
  },
  computed: {
    quizId() {
      return this.$route.params.quizId;
    },
  },
};
</script>

<template>
  <div class="quiz-summary">
    <quizSummary :quizId="quizId" />
  </div>
</template>

<style scoped>
.quiz-summary {
  height: 100vh;
  overflow-y: auto;
}
</style>
