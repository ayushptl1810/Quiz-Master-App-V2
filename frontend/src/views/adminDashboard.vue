<script>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useToast } from "vue-toastification";

import adminList from "../components/adminList.vue";
import RadarChartAdmin from "../charts/RadarChartAdmin.vue";
import BarChartAdmin from "../charts/BarChartAdmin.vue";

export default {
  name: "adminDashboard",
  components: {
    adminList,
    RadarChartAdmin,
    BarChartAdmin,
  },
  setup() {
    const subjectData = ref([]);
    const loading = ref(false);
    const error = ref(null);
    const router = useRouter();
    const toast = useToast();

    const fetchSubjectData = async () => {
      try {
        loading.value = true;
        error.value = null;

        const token = localStorage.getItem("token");
        if (!token) {
          router.push("/");
        }

        const res = await fetch("http://127.0.0.1:5000/admin-chart", {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        });

        const data = await res.json();
        subjectData.value = data.subject_data || [];
      } catch (e) {
        error.value = e.message || "Error loading chart data";
        console.error("Error fetching subject data:", e);
      } finally {
        loading.value = false;
      }
    };

    const handleLogout = async () => {
      try {
        await fetch("http://127.0.0.1:5000/logout", {
          method: "POST",
        });
      } catch (error) {
        console.error("Logout failed:", error);
        toast.error("Logout failed");
      }
      localStorage.removeItem("token");
      toast.success("Logged out successfully");
      router.push("/");
    };

    const generateReport = async () => {
      try {
        const token = localStorage.getItem("token");
        const response = await fetch(
          "http://127.0.0.1:5000/generate-admin-report",
          {
            headers: { Authorization: `Bearer ${token}` },
          }
        );

        toast.success("Admin report generation started");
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
        const filename = `admin_report.csv`;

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

        toast.success("Admin report downloaded successfully");
      } catch (error) {
        console.error("Error downloading report:", error);
        toast.error("Failed to download report");
      }
    };

    onMounted(() => {
      fetchSubjectData();
    });

    return {
      subjectData,
      fetchSubjectData,
      handleLogout,
      generateReport,
      downloadReport,
    };
  },
};
</script>

<template>
  <div class="admin-dashboard-container">
    <div class="admin-header">
      <h1 class="admin-dashboard-title">Admin Dashboard</h1>
      <div class="button-list">
        <a href="#" @click.prevent="handleLogout" class="btn logout-btn"
          >Logout</a
        >
        <button class="btn report-btn" @click="generateReport">
          Download Report
        </button>
        <a href="/manage-students" class="btn manage-students-btn"
          ><svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            stroke="currentColor"
          >
            <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
            <g
              id="SVGRepo_tracerCarrier"
              stroke-linecap="round"
              stroke-linejoin="round"
            ></g>
            <g id="SVGRepo_iconCarrier">
              <g id="User / Users">
                <path
                  id="Vector"
                  d="M21 19.9999C21 18.2583 19.3304 16.7767 17 16.2275M15 20C15 17.7909 12.3137 16 9 16C5.68629 16 3 17.7909 3 20M15 13C17.2091 13 19 11.2091 19 9C19 6.79086 17.2091 5 15 5M9 13C6.79086 13 5 11.2091 5 9C5 6.79086 6.79086 5 9 5C11.2091 5 13 6.79086 13 9C13 11.2091 11.2091 13 9 13Z"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                ></path>
              </g>
            </g></svg
          >Manage Students</a
        >
      </div>
    </div>
    <div class="admin-dashboard-center">
      <adminList @data-updated="fetchSubjectData" />
      <div class="row row-cols-1">
        <div class="col">
          <RadarChartAdmin :subjectData="subjectData" />
        </div>
        <div class="col">
          <BarChartAdmin :subjectData="subjectData" />
        </div>
      </div>
    </div>
  </div>
</template>

<style>
html,
body,
#app {
  height: 100%;
  min-height: 100vh;
  overflow-y: auto;
}

.admin-dashboard-container {
  margin-inline: 3rem;
}

.admin-dashboard-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #fff;
  text-align: center;
  margin-top: 2.5rem;
  margin-bottom: 1.5rem;
  letter-spacing: 0.5px;
}
.admin-dashboard-center {
  width: 100%;
  padding: 0 1.5rem 2rem 1.5rem;
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  gap: 2rem;
}

.btn {
  border: none;
  border-radius: 0.7rem;
  padding: 0.7rem 1.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px 0 rgba(30, 41, 59, 0.08);
  transition: background 0.2s, color 0.2s;
}

.logout-btn {
  background: #06b6d4;
  color: #fff;
}
.logout-btn:hover {
  background: #22d3ee;
  color: #2a2a2a;
}

.report-btn {
  background: #f59e0b;
  color: #fff;
}

.report-btn:hover {
  background: #fbbf24;
  color: #334155;
}

.manage-students-btn {
  background: #06b6d4;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.manage-students-btn:hover {
  background: #22d3ee;
  color: #2a2a2a;
}

.button-list {
  display: flex;
  gap: 1rem;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-inline: 1.5rem;
}
</style>
