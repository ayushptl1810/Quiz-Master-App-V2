<script>
import { ref } from "vue";
import Sidebar from "../components/sidebar.vue";
import StudentDashboard from "../components/student_dashboard.vue";
import StudentSummary from "../components/student_summary.vue";
import { useToast } from "vue-toastification";
import axios from "axios";

export default {
  name: "StudentDashboardView",
  components: {
    Sidebar,
    StudentDashboard,
    StudentSummary,
  },

  setup() {
    const current_page = ref("dashboard");
    const toast = useToast();
    const switch_page = (page) => {
      current_page.value = page;
    };

    const generate_report = async () => {
      try {
        const token = localStorage.getItem("token");
        await axios.get(`${import.meta.env.VITE_API_URL}/generate-user-report`, {
          headers: { Authorization: `Bearer ${token}` },
        });

        toast.success("User report generation started");
        setTimeout(() => {
          download_report();
        }, 2000);
      } catch (error) {
        toast.error("Failed to generate report");
      }
    };

    const download_report = async () => {
      try {
        const token = localStorage.getItem("token");
        const payload = JSON.parse(atob(token.split(".")[1]));
        const username = payload.username;

        const filename = `user_report_${username}.csv`;
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/download-report/${filename}`,
          {
            headers: { Authorization: `Bearer ${token}` },
            responseType: "blob",
          }
        );

        const url = window.URL.createObjectURL(data);
        const link = document.createElement("a");

        link.href = url;
        link.setAttribute("download", filename);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);

        toast.success("User report downloaded successfully");
      } catch (error) {
        toast.error("Failed to download report");
      }
    };

    return {
      current_page,
      switch_page,
      generate_report,
      download_report,
    };
  },
};
</script>

<template>
  <div class="dashboard-container">
    <Sidebar @switch-page="switch_page" />
    <div class="content">
      <div v-if="current_page === 'dashboard'">
        <StudentDashboard />
      </div>
      <div v-else-if="current_page === 'summary'">
        <div class="header">
          <h1 class="h2 mt-3 pb-2">Summary</h1>
          <button class="add-btn" @click.stop="generate_report()">
            <svg
              width="18"
              height="18"
              fill="none"
              stroke="#2563eb"
              stroke-width="2"
              viewBox="0 0 24 24"
              style="margin-right: 0.5rem"
            >
              <circle cx="12" cy="12" r="10" />
              <path d="M12 8v8M8 12h8" />
            </svg>
            Generate Report
          </button>
        </div>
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

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0;
}
</style>
