<script>
import { computed } from "vue";
import { useRoute } from "vue-router";
import quizComponent from "../components/quizComponent.vue";

export default {
  name: "quizPage",
  components: { quizComponent },

  setup() {
    const route = useRoute();
    const quizId = computed(() => route.params.quizId);
    return { quizId };
  },
};
</script>

<template>
  <div class="quiz-page">
    <quizComponent :quizId="quizId" />
  </div>
</template>

<style scoped>
.quiz-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  width: 100vw;
}
</style>
