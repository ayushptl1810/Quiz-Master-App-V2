<script>
import { ref } from "vue";
import Sidebar from "../components/sidebar.vue";
import StudentDashboard from "../components/student_dashboard.vue";
import StudentSummary from "../components/student_summary.vue";

export default {
  name: "StudentDashboardView",
  components: {
    Sidebar,
    StudentDashboard,
    StudentSummary,
  },
  setup() {
    const currentPage = ref("dashboard");

    const switchPage = (page) => {
      currentPage.value = page;
    };

    return {
      currentPage,
      switchPage,
    };
  },
};
</script>

<template>
  <div class="dashboard-container">
    <Sidebar @switch-page="switchPage" />
    <div class="content">
      <div v-if="currentPage === 'dashboard'">
        <StudentDashboard />
      </div>
      <div v-else-if="currentPage === 'summary'">
        <h1 class="h2 mt-3 mb-4 pb-2">Summary</h1>
        <StudentSummary />
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-container {
  display: flex;
  height: 100vh;
}

.content {
  flex: 1;
  padding: 2rem;
  background: linear-gradient(to bottom, #020b19, #071a45, #0a1f61);
  overflow-y: auto;
  overflow-x: hidden;
  margin-right: 20px;
}
</style>
