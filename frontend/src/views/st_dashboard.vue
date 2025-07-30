<script>
import { ref } from "vue";
import Sidebar from "../components/sidebar.vue";
import StudentDashboard from "../components/student_dashboard.vue";
import StudentSummary from "../components/student_summary.vue";
import { useToast } from "vue-toastification";

export default {
  name: "StudentDashboardView",
  components: {
    Sidebar,
    StudentDashboard,
    StudentSummary,
  },
  setup() {
    const currentPage = ref("dashboard");
    const toast = useToast();
    const switchPage = (page) => {
      currentPage.value = page;
    };

    const generateReport = async () => {
      try {
        const token = localStorage.getItem("token");
        const response = await fetch(
          "http://127.0.0.1:5000/generate-user-report",
          {
            headers: { Authorization: `Bearer ${token}` },
          }
        );

        toast.success("User report generation started");
        setTimeout(() => {
          downloadReport();
        }, 2000);
      } catch (error) {
        console.error("Error generating report:", error);
        toast.error("Failed to generate report");
      }
    };

    const downloadReport = async () => {
      try {
        const token = localStorage.getItem("token");
        let username = localStorage.getItem("username");
        if (!username) {
          const payload = JSON.parse(atob(token.split(".")[1]));
          username = payload.username;
        }
        const filename = `user_report_${username}.csv`;

        const response = await fetch(
          `http://127.0.0.1:5000/download-report/${filename}`,
          {
            headers: { Authorization: `Bearer ${token}` },
          }
        );

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", filename);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);

        toast.success("User report downloaded successfully");
      } catch (error) {
        console.error("Error downloading report:", error);
        toast.error("Failed to download report");
      }
    };

    return {
      currentPage,
      switchPage,
      generateReport,
      downloadReport,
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
        <div class="header">
          <h1 class="h2 mt-3 mb-4 pb-2">Summary</h1>
          <button class="add-btn" @click.stop="generateReport()">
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
