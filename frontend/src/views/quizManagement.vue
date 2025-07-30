<script>
import { ref, computed } from "vue";
import { useRoute } from "vue-router";
import { useToast } from "vue-toastification";
import quizTable from "../components/quizTable.vue";

export default {
  name: "quizManagement",
  components: { quizTable },

  setup() {
    const route = useRoute();
    const toast = useToast();
    const chapterName = computed(() => route.params.chapterName);

    function handleBack() {
      route.push("/admin-dashboard");
      toast.success("Going back to Dashboard");
    }

    return {
      chapterName,
      route,
      handleBack,
    };
  },
};
</script>

<template>
  <div class="admin-container">
    <div class="table-header">
      <h1 class="admin-title">Quiz Management</h1>
      <div class="button-list">
        <button class="add-btn" @click="handleBack">← Back to Dashboard</button>
      </div>
    </div>
    <quizTable :chapterName="chapterName" />
  </div>
</template>
