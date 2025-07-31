<script>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import quizTable from "../components/quizTable.vue";

export default {
  name: "quizManagement",
  components: { quizTable },

  setup() {
    const route = useRoute();
    const router = useRouter();
    const toast = useToast();
    const chapter_name = computed(() => route.params.chapter_name);

    function navigate_back() {
      router.push("/admin-dashboard");
      toast.success("Going back to Dashboard");
    }

    return {
      chapter_name,
      route,
      navigate_back,
    };
  },
};
</script>

<template>
  <div class="admin-container">
    <div class="table-header">
      <h1 class="admin-title">Quiz Management</h1>
      <div class="button-list">
        <button class="add-btn" @click="navigate_back">
          ← Back to Dashboard
        </button>
      </div>
    </div>
    <quizTable :chapter_name="chapter_name" />
  </div>
</template>
