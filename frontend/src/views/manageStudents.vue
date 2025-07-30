<script>
import { useToast } from "vue-toastification";
import { useRouter } from "vue-router";
import studentList from "../components/studentList.vue";

export default {
  name: "manageStudents",
  components: {
    studentList,
  },
  data() {
    return {
      students: [],
      toast: useToast(),
      router: useRouter(),
    };
  },
  methods: {
    handleBack() {
      this.toast.success("Going back to Dashboard");
      this.router.push("/admin-dashboard");
    },
  },
};
</script>

<template>
  <div class="quiz-management-container">
    <div class="quiz-management-header">
      <h1 class="quiz-management-title">Student Management</h1>
      <div class="button-list">
        <button class="dashboard-btn" @click="handleBack">
          Back to Dashboard
        </button>
      </div>
    </div>
    <studentList />
  </div>
</template>

<style>
.quiz-management-container {
  margin-inline: 5rem;
}

.quiz-management-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.quiz-management-title {
  font-size: 2.5rem;
  font-weight: 800;
  color: #fff;
  text-align: center;
  margin-top: 2.5rem;
  margin-bottom: 1.5rem;
  letter-spacing: 0.5px;
}

.dashboard-btn {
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
.dashboard-btn:hover {
  background: #fbbf24;
  color: #334155;
}
</style>
