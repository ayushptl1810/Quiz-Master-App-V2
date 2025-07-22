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

        if (!res.ok) throw new Error("Failed to fetch subject data");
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

    onMounted(() => {
      fetchSubjectData();
    });

    return {
      subjectData,
      fetchSubjectData,
      handleLogout,
    };
  },
};
</script>

<template>
  <div class="admin-dashboard-container">
    <div class="admin-header">
      <h1 class="admin-dashboard-title">Admin Dashboard</h1>
      <div class="button-list">
        <a href="#" @click.prevent="handleLogout" class="logout-btn">Logout</a>
        <button class="report-btn">Download Report</button>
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

.logout-btn {
  background: #06b6d4;
  color: #fff;
  border: none;
  border-radius: 0.7rem;
  padding: 0.7rem 1.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px 0 rgba(30, 41, 59, 0.08);
  transition: background 0.2s, color 0.2s;
}
.logout-btn:hover {
  background: #22d3ee;
  color: #2a2a2a;
}

.report-btn {
  background: #f59e0b;
  color: #fff;
  border: none;
  border-radius: 0.7rem;
  padding: 0.7rem 1.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px 0 rgba(30, 41, 59, 0.08);
  transition: background 0.2s, color 0.2s;
}
.report-btn:hover {
  background: #fbbf24;
  color: #334155;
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
