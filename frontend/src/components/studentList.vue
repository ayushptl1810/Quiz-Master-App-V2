<script>
import { useToast } from "vue-toastification";
import StudentSummary from "./student_summary.vue";
import axios from "axios";

export default {
  name: "studentList",
  components: {
    StudentSummary,
  },

  data() {
    return {
      all_students: [],
      toast: useToast(),
      show_student_summary: false,
      selected_student_id: null,
      search_query: "",
    };
  },

  computed: {
    filtered_students() {
      if (!this.search_query.trim()) {
        return this.all_students;
      }

      const query = this.search_query.toLowerCase().trim();
      return this.all_students.filter((student) =>
        student.student_name.toLowerCase().includes(query)
      );
    },
  },

  methods: {
    async fetch_students_func() {
      try {
        const token = localStorage.getItem("token");
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/fetch-students`,
          {
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );

        this.all_students = data.student_list;
        this.toast.success("Students fetched successfully");
      } catch (error) {
        this.toast.error("Error fetching students");
      }
    },

    async delete_student_func(student_id) {
      try {
        const token = localStorage.getItem("token");
        await axios.delete(
          `${import.meta.env.VITE_API_URL}/delete-student/${student_id}`,
          {
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );
        this.toast.success("Student deleted successfully");
        this.fetch_students_func();
      } catch (error) {
        this.toast.error("Error deleting student");
      }
    },

    view_student_summary_func(student_id) {
      this.selected_student_id = student_id;
      this.show_student_summary = true;
    },

    close_student_summary_func() {
      this.show_student_summary = false;
      this.selected_student_id = null;
    },
  },

  mounted() {
    this.fetch_students_func();
  },
};
</script>

<template>
  <div class="table-container">
    <div class="table-header">
      <h3 class="table-title">Students</h3>
      <div class="search-container">
        <input
          type="text"
          v-model="search_query"
          placeholder="Search students by name..."
          class="form-control search-input"
        />
        <div v-if="search_query" class="search-results-info">
          Showing {{ filtered_students.length }} of
          {{ all_students.length }} students
        </div>
        <div v-else class="search-results-info">
          Showing all {{ all_students.length }} students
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
          <tr v-for="student in filtered_students" :key="student.student_id">
            <td>{{ student.student_name }}</td>
            <td>{{ student.student_email }}</td>
            <td>{{ student.student_qualification }}</td>
            <td>{{ student.quizzes_taken }}</td>
            <td>
              <div class="action-btn-container">
                <button
                  class="action-btn delete-btn"
                  @click.stop="delete_student_func(student.student_id)"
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
                  class="action-btn manage-btn"
                  @click.stop="view_student_summary_func(student.student_id)"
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
      v-if="show_student_summary"
      class="modal fade show modal-overlay"
      tabindex="-1"
      style="display: block"
      @click="close_student_summary_func"
    >
      <div class="modal-dialog modal-xl" @click.stop>
        <div class="modal-content bg-dark text-light">
          <div class="modal-header">
            <h5 class="modal-title">Student Summary</h5>
            <button
              type="button"
              class="btn-close"
              @click="close_student_summary_func"
            ></button>
          </div>
          <div class="modal-body">
            <StudentSummary />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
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
</style>
