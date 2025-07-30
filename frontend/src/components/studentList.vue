<script>
import { useToast } from "vue-toastification";
import StudentSummary from "./student_summary.vue";

export default {
  name: "studentList",
  components: {
    StudentSummary,
  },
  data() {
    return {
      allStudents: [],
      toast: useToast(),
      showStudentSummary: false,
      selectedStudentId: null,
      searchQuery: "",
    };
  },
  computed: {
    filteredStudents() {
      if (!this.searchQuery.trim()) {
        return this.allStudents;
      }
      const query = this.searchQuery.toLowerCase().trim();
      console.log(query);
      console.log(this.allStudents);
      return this.allStudents.filter((student) =>
        student.student_name.toLowerCase().includes(query)
      );
    },
  },
  methods: {
    async fetchStudents() {
      try {
        const token = localStorage.getItem("token");
        console.log(
          "Fetching students with token:",
          token ? "Token exists" : "No token"
        );

        const response = await fetch("http://127.0.0.1:5000/fetch-students", {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        });

        console.log("Response status:", response.status);
        const data = await response.json();
        console.log("API Response data:", data);

        this.allStudents = data.student_list || [];
        console.log("allStudents after assignment:", this.allStudents);

        this.toast.success("Students fetched successfully");
      } catch (error) {
        console.error("Error fetching students:", error);
        this.toast.error("Error fetching students");
      }
    },
    async handleDeleteStudent(student_id) {
      try {
        const token = localStorage.getItem("token");
        const response = await fetch(
          `http://127.0.0.1:5000/delete-student/${student_id}`,
          {
            method: "DELETE",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );
        this.toast.success("Student deleted successfully");
        this.fetchStudents();
      } catch (error) {
        this.toast.error("Error deleting student");
      }
    },
    handleViewStudent(student_id) {
      this.selectedStudentId = student_id;
      this.showStudentSummary = true;
    },
    closeStudentSummary() {
      this.showStudentSummary = false;
      this.selectedStudentId = null;
    },
  },
  mounted() {
    console.log("Component mounted, fetching students...");
    this.fetchStudents();
  },
};
</script>

<template>
  <div class="student-list-container">
    <div class="student-list-header">
      <h3 class="student-list-title">Students</h3>
      <div class="search-container">
        <input
          type="text"
          v-model="searchQuery"
          placeholder="Search students by name..."
          class="form-control search-input"
        />
        <div v-if="searchQuery" class="search-results-info">
          Showing {{ filteredStudents.length }} of
          {{ allStudents.length }} students
        </div>
        <div v-else class="search-results-info">
          Showing all {{ allStudents.length }} students
        </div>
      </div>
    </div>
    <div class="table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th scope="col">Student Name</th>
            <th scope="col">Email</th>
            <th scope="col">Qualification</th>
            <th scope="col">Quizzes Taken</th>
            <th scope="col">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in filteredStudents" :key="student.student_id">
            <td>{{ student.student_name }}</td>
            <td>{{ student.student_email }}</td>
            <td>{{ student.student_qualification }}</td>
            <td>{{ student.quizzes_taken }}</td>
            <td>
              <div class="action-btn-container">
                <button
                  class="action-btn delete-btn"
                  @click.stop="handleDeleteStudent(student.student_id)"
                  title="Delete"
                >
                  <svg
                    width="24"
                    height="24"
                    viewBox="0 0 24 24"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                    stroke="#000000"
                  >
                    <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                    <g
                      id="SVGRepo_tracerCarrier"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    ></g>
                    <g id="SVGRepo_iconCarrier">
                      <path
                        d="M10 12L14 16M14 12L10 16M18 6L17.1991 18.0129C17.129 19.065 17.0939 19.5911 16.8667 19.99C16.6666 20.3412 16.3648 20.6235 16.0011 20.7998C15.588 21 15.0607 21 14.0062 21H9.99377C8.93927 21 8.41202 21 7.99889 20.7998C7.63517 20.6235 7.33339 20.3412 7.13332 19.99C6.90607 19.5911 6.871 19.065 6.80086 18.0129L6 6M4 6H20M16 6L15.7294 5.18807C15.4671 4.40125 15.3359 4.00784 15.0927 3.71698C14.8779 3.46013 14.6021 3.26132 14.2905 3.13878C13.9376 3 13.523 3 12.6936 3H11.3064C10.477 3 10.0624 3 9.70951 3.13878C9.39792 3.26132 9.12208 3.46013 8.90729 3.71698C8.66405 4.00784 8.53292 4.40125 8.27064 5.18807L8 6"
                        stroke="#ff0000"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                      ></path>
                    </g>
                  </svg>
                </button>

                <button
                  class="action-btn view-btn"
                  @click.stop="handleViewStudent(student.student_id)"
                >
                  <svg
                    version="1.1"
                    id="Uploaded to svgrepo.com"
                    xmlns="http://www.w3.org/2000/svg"
                    xmlns:xlink="http://www.w3.org/1999/xlink"
                    viewBox="0 0 32 32"
                    width="24"
                    height="24"
                    xml:space="preserve"
                    fill="#ffffff"
                  >
                    <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                    <g
                      id="SVGRepo_tracerCarrier"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    ></g>
                    <g id="SVGRepo_iconCarrier">
                      <path
                        class="afiado_een"
                        d="M6,11h4v17H6V11z M22,16v12h4V16H22z M14,28h4V4h-4V28z"
                      ></path>
                    </g>
                  </svg>
                  View Student
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div
      v-if="showStudentSummary"
      class="modal fade show modal-overlay"
      tabindex="-1"
      style="display: block"
      @click="closeStudentSummary"
    >
      <div class="modal-dialog modal-dialog-centered modal-xl" @click.stop>
        <div class="modal-content modal-content">
          <div class="modal-header modal-header">
            <h5 class="modal-title modal-title">Student Summary</h5>
            <button
              type="button"
              class="btn-close btn-close-white btn-close"
              @click="closeStudentSummary"
            ></button>
          </div>
          <div class="modal-body modal-body">
            <StudentSummary />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.student-list-container {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  margin-top: 1.5rem;
  margin-bottom: 1.5rem;
  padding: 1.5rem;
  border-radius: 0.75rem;
  box-shadow: 0 0 25px rgba(128, 90, 213, 0.4);
}
.student-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}
.student-list-title {
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  text-align: center;
  margin-bottom: 1rem;
}

.search-container {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.5rem;
}

.search-input {
  width: 20rem;
}

.search-results-info {
  font-size: 0.875rem;
  color: #c7d2fe;
  font-weight: 500;
}

.table-wrapper {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  overflow: hidden;
  transition: box-shadow 300ms ease-in-out;
}

.table-wrapper:hover {
  box-shadow: 0 0 25px rgba(128, 90, 213, 0.4);
}

.data-table {
  width: 100%;
  text-align: left;
  border-collapse: collapse;

  th,
  td {
    padding: 1rem;
  }
  thead {
    font-size: 0.875rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;

    th {
      background-color: rgba(45, 27, 123, 0.5);
    }
  }
  tbody tr {
    border-top: 1px solid rgba(55, 65, 81, 0.5);
    transition: background-color 200ms ease-in-out;
  }
}

.data-table tbody tr:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.action-btn-container {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.action-btn {
  border: none;
  outline: none;
  padding: 0.38rem 0.7rem;
  border-radius: 0.7rem;
  font-size: 1.01rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.18s;
  display: flex;
  align-items: center;
}
.view-btn {
  background: #7c3aed;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.view-btn:hover {
  background: #6d28d9;
}
.delete-btn {
  background: #fee2e2;
  color: #ef4444;
}
.delete-btn:hover {
  background: #fecaca;
}

.modal-overlay {
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(5px);
}

.modal-content {
  background: linear-gradient(to bottom, #020b19, #071a45, #0a1f61);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  box-shadow: 0 0 25px rgba(128, 90, 213, 0.4);
}

.modal-header {
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 1.5rem 2rem;
}

.modal-title {
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0;
}

.modal-body {
  padding: 2rem;
}

.modal-footer {
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  padding: 1.5rem 2rem;
}

.form-control {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #fff;
}

.form-control::placeholder {
  color: rgba(255, 255, 255, 0.6);
}

.form-control:focus {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
  box-shadow: 0 0 0 0.2rem rgba(124, 58, 237, 0.25);
}

.form-select {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #fff;
}

.form-select:focus {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
  box-shadow: 0 0 0 0.2rem rgba(124, 58, 237, 0.25);
}

.form-label {
  color: #c7d2fe !important;
}

.option {
  background: #1e293b;
  color: #fff;
}

.btn-close {
  filter: invert(1);
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #fff;
  border-radius: 0.7rem;
  font-weight: 600;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
}

.btn-primary {
  background: #7c3aed;
  border: none;
  border-radius: 0.7rem;
  font-weight: 600;
}

.btn-primary:hover {
  background: #6d28d9;
}
</style>
