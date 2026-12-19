<script>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useToast } from "vue-toastification";

import adminList from "../components/adminList.vue";
import RadarChartAdmin from "../charts/RadarChartAdmin.vue";
import BarChartAdmin from "../charts/BarChartAdmin.vue";
import axios from "axios";

export default {
  name: "adminDashboard",
  components: {
    adminList,
    RadarChartAdmin,
    BarChartAdmin,
  },

  setup() {
    const subject_data = ref([]);
    const loading = ref(false);
    const router = useRouter();
    const toast = useToast();

    const fetch_admin_data = async () => {
      try {
        loading.value = true;
        const token = localStorage.getItem("token");
        if (!token) {
          router.push("/");
        }

        const { data } = await axios.get(`${import.meta.env.VITE_API_URL}/admin-chart`, {
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        });

        subject_data.value = data.subject_data;
      } catch (error) {
        toast.error("Error fetching subject data");
      } finally {
        loading.value = false;
      }
    };

    const logout_func = async () => {
      try {
        await axios.post(`${import.meta.env.VITE_API_URL}/logout`);
      } catch (error) {
        toast.error("Logout failed");
      }

      localStorage.removeItem("token");
      toast.success("Logged out successfully");
      router.push("/");
    };

    const generate_report = async () => {
      try {
        const token = localStorage.getItem("token");
        await axios.get(`${import.meta.env.VITE_API_URL}/generate-admin-report`, {
          headers: { Authorization: `Bearer ${token}` },
        });

        toast.success("Admin report generation started");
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
        const filename = `admin_report.csv`;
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
        toast.success("Admin report downloaded successfully");
      } catch (error) {
        toast.error("Failed to download report");
      }
    };

    onMounted(() => {
      fetch_admin_data();
    });

    return {
      subject_data,
      fetch_admin_data,
      logout_func,
      generate_report,
      download_report,
    };
  },
};
</script>

<template>
  <div class="admin-container">
    <div class="admin-header">
      <h1 class="admin-title">Admin Dashboard</h1>
      <div class="button-list">
        <a href="#" @click.prevent="logout_func" class="add-btn svg-btn"
          ><svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            stroke="#2563eb"
          >
            <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
            <g
              id="SVGRepo_tracerCarrier"
              stroke-linecap="round"
              stroke-linejoin="round"
            ></g>
            <g id="SVGRepo_iconCarrier">
              <path
                d="M15 12L2 12M2 12L5.5 9M2 12L5.5 15"
                stroke="#2563eb"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              ></path>
              <path
                d="M9.00195 7C9.01406 4.82497 9.11051 3.64706 9.87889 2.87868C10.7576 2 12.1718 2 15.0002 2L16.0002 2C18.8286 2 20.2429 2 21.1215 2.87868C22.0002 3.75736 22.0002 5.17157 22.0002 8L22.0002 16C22.0002 18.8284 22.0002 20.2426 21.1215 21.1213C20.3531 21.8897 19.1752 21.9862 17 21.9983M9.00195 17C9.01406 19.175 9.11051 20.3529 9.87889 21.1213C10.5202 21.7626 11.4467 21.9359 13 21.9827"
                stroke="#2563eb"
                stroke-width="2"
                stroke-linecap="round"
              ></path>
            </g></svg
          >Logout</a
        >
        <button class="add-btn" @click="generate_report">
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
            <path d="M12 8v8M8 12h8" /></svg
          >Generate Report
        </button>
        <a href="/manage-students" class="add-btn svg-btn"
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
      <adminList @data-updated="fetch_admin_data" />
      <div class="row row-cols-1">
        <div class="col">
          <RadarChartAdmin :subject_data="subject_data" />
        </div>
        <div class="col">
          <BarChartAdmin :subject_data="subject_data" />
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

a:hover {
  color: #2563eb;
}

.svg-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.admin-container {
  margin-inline: 3rem;
}

.admin-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #fff;
  margin-top: 2.5rem;
  margin-bottom: 1.5rem;
}
.admin-dashboard-center {
  width: 100%;
  padding: 0 1.5rem 2rem 1.5rem;
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  gap: 2rem;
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
