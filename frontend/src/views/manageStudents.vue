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
  <div class="admin-container">
    <div class="table-header">
      <h1 class="admin-title">Student Management</h1>
      <div class="button-list">
        <button class="add-btn" @click="handleBack">← Back to Dashboard</button>
      </div>
    </div>
    <studentList />
  </div>
</template>
