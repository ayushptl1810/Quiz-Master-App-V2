<script>
import { computed } from "vue";
import { useRoute } from "vue-router";
import quizSummary from "../components/quizSummary.vue";

export default {
  name: "quizSummaryPage",
  components: { quizSummary },

  setup() {
    const route = useRoute();
    const quiz_id = computed(() => route.params.quiz_id);
    return { quiz_id };
  },
};
</script>

<template>
  <div class="quiz-summary">
    <quizSummary :quiz_id="quiz_id" />
  </div>
</template>

<style scoped>
.quiz-summary {
  height: 100vh;
  overflow-y: auto;
}
</style>
