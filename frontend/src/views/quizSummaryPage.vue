<script>
import { computed } from "vue";
import { useRoute } from "vue-router";
import quizSummary from "../components/quizSummary.vue";

export default {
  name: "quizSummaryPage",
  components: { quizSummary },

  setup() {
    const route = useRoute();
    const quizId = computed(() => route.params.quizId);
    return { quizId };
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
