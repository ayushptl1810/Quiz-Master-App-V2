<script>
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "quizTable",
  props: {
    chapter_name: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      quiz_list: [],
      show_quiz_modal: false,
      is_edit_quiz: false,
      quiz_form: {
        quiz_name: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      },
      original_quiz_name: "",
      show_questions_modal: false,
      questions: [],
      toast: useToast(),
      show_question_modal: false,
      is_edit_question: false,
      question_form: {
        question_statement: "",
        option_a: "",
        option_b: "",
        option_c: "",
        option_d: "",
        correct_answer: "",
      },
      original_question_id: "",
      current_quiz_name: "",
      current_options: [],
    };
  },
  methods: {
    edit_quiz_func(quiz) {
      this.is_edit_quiz = true;
      this.quiz_form = {
        quiz_name: quiz.quiz_name,
        date_of_quiz: quiz.date_of_quiz || "",
        time_duration: quiz.time_duration || "",
        remarks: quiz.remarks || "",
      };
      this.original_quiz_name = quiz.quiz_name;
      this.show_quiz_modal = true;
    },

    close_quiz_modal() {
      this.show_quiz_modal = false;
      this.is_edit_quiz = false;
      this.quiz_form = {
        quiz_name: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      };
      this.original_quiz_name = "";
    },

    close_questions_modal() {
      this.show_questions_modal = false;
    },

    add_question_func() {
      this.is_edit_question = false;
      this.question_form = {
        question_statement: "",
        option_a: "",
        option_b: "",
        option_c: "",
        option_d: "",
        correct_answer: "1",
      };
      this.current_options = ["", "", "", ""];
      this.show_question_modal = true;
    },

    edit_question_func(question) {
      this.is_edit_question = true;
      this.current_options = [
        question.option_a,
        question.option_b,
        question.option_c,
        question.option_d,
      ];

      let correct_answer_index = "1";
      if (question.correct_answer === question.option_a) {
        correct_answer_index = "1";
      } else if (question.correct_answer === question.option_b) {
        correct_answer_index = "2";
      } else if (question.correct_answer === question.option_c) {
        correct_answer_index = "3";
      } else if (question.correct_answer === question.option_d) {
        correct_answer_index = "4";
      }

      this.question_form = {
        question_statement: question.question_statement,
        option_a: question.option_a,
        option_b: question.option_b,
        option_c: question.option_c,
        option_d: question.option_d,
        correct_answer: correct_answer_index,
      };

      this.original_question_id = question.question_id;
      this.show_question_modal = true;
    },

    close_question_modal() {
      this.is_edit_question = false;
      this.show_question_modal = false;
    },

    open_questions_modal(quiz) {
      this.current_quiz_name = quiz.quiz_name;
      this.fetch_questions_func(this.current_quiz_name);
      this.show_questions_modal = true;
    },

    async delete_question_func(question) {
      if (confirm(`Delete question: ${question.question_statement}?`)) {
        try {
          const token = localStorage.getItem("token");
          await axios.delete(
            `${import.meta.env.VITE_API_URL}/delete-question/${question.question_id}`,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Question deleted successfully");
          await this.fetch_questions_func(this.current_quiz_name);
        } catch (error) {
          this.toast.error("Failed to delete question");
        }
      }
    },

    async delete_quiz_func(quiz) {
      if (confirm(`Are you sure you want to delete quiz: ${quiz.quiz_name}?`)) {
        try {
          const token = localStorage.getItem("token");
          await axios.delete(
            `${import.meta.env.VITE_API_URL}/delete-quiz/${encodeURIComponent(
              quiz.quiz_name
            )}`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
          this.toast.success("Quiz deleted successfully");
          this.fetch_quizzes_func();
        } catch (error) {
          this.toast.error("Failed to delete quiz");
        }
      }
    },

    async save_question_func() {
      const token = localStorage.getItem("token");
      const correct_answer_map = { 1: "A", 2: "B", 3: "C", 4: "D" };
      const correct_answer_letter =
        correct_answer_map[this.question_form.correct_answer];

      const question_data = {
        question_statement: this.question_form.question_statement,
        options: [
          this.question_form.option_a,
          this.question_form.option_b,
          this.question_form.option_c,
          this.question_form.option_d,
        ],
        correct_answer: correct_answer_letter,
        quiz_name: this.current_quiz_name,
      };

      try {
        if (this.is_edit_question) {
          await axios.put(
            `${import.meta.env.VITE_API_URL}/update-question/${this.original_question_id}`,
            question_data,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Question updated successfully");
        } else {
          await axios.post(
            `${import.meta.env.VITE_API_URL}/add-question`,
            question_data,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Question added successfully");
        }

        this.show_question_modal = false;
        this.fetch_questions_func(this.current_quiz_name);
      } catch (error) {
        this.toast.error("Failed to save question");
      }
    },

    async fetch_questions_func(quizName) {
      try {
        const token = localStorage.getItem("token");
        const { data } = await axios.get(
          `${import.meta.env.VITE_API_URL}/fetch_questions/${encodeURIComponent(
            quizName
          )}`,
          {
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );
        this.questions = data.questions;
      } catch (error) {
        this.toast.error("Failed to fetch questions");
      }
    },

    async submit_quiz_func() {
      const token = localStorage.getItem("token");
      try {
        if (this.is_edit_quiz) {
          await axios.put(
            `${import.meta.env.VITE_API_URL}/edit-quiz/${encodeURIComponent(
              this.original_quiz_name
            )}`,
            {
              quiz_name: this.quiz_form.quiz_name,
              date_of_quiz: this.quiz_form.date_of_quiz,
              time_duration: this.quiz_form.time_duration,
              remarks: this.quiz_form.remarks,
              chapter_name: this.chapter_name,
            },
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Quiz updated successfully");
        } else {
          await axios.post(
            `${import.meta.env.VITE_API_URL}/add-quiz`,
            {
              quiz_name: this.quiz_form.quiz_name,
              date_of_quiz: this.quiz_form.date_of_quiz,
              time_duration: this.quiz_form.time_duration,
              remarks: this.quiz_form.remarks,
              chapter_name: this.chapter_name,
            },
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Quiz added successfully");
        }
        this.show_quiz_modal = false;
        this.fetch_quizzes_func();
      } catch (error) {
        this.toast.error("Failed to save quiz");
      }
    },

    async fetch_quizzes_func() {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/");
      }
      const { data } = await axios.get(
        `${import.meta.env.VITE_API_URL}/quiz-management/${encodeURIComponent(
          this.chapter_name
        )}`,
        {
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        }
      );
      this.quiz_list = data.quiz_list;
    },
  },

  mounted() {
    this.fetch_quizzes_func();
  },
};
</script>

<template>
  <div class="table-container">
    <div class="table-header">
      <h3 v-if="quiz_list.length > 0" class="table-title">
        {{ quiz_list[0].subject_name }} - {{ chapter_name }}
      </h3>
      <h3 v-else class="table-title">
        {{ chapter_name }}
      </h3>
      <button class="add-btn" @click.stop="show_quiz_modal = true">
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
        Add Quiz
      </button>
    </div>
    <div class="table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th scope="col">Quiz Name</th>
            <th scope="col">Questions</th>
            <th scope="col">Date of Quiz</th>
            <th scope="col">Time Duration</th>
            <th scope="col">Remarks</th>
            <th scope="col">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="quiz in quiz_list" :key="quiz.quiz_id">
            <td>{{ quiz.quiz_name }}</td>
            <td>{{ quiz.total_questions }}</td>
            <td>{{ quiz.date_of_quiz }}</td>
            <td>{{ quiz.time_duration }}</td>
            <td>{{ quiz.remarks }}</td>
            <td>
              <div class="action-btn-container">
                <button
                  class="action-btn edit-btn"
                  @click.stop="edit_quiz_func(quiz)"
                  title="Edit"
                >
                  <svg
                    width="24"
                    height="24"
                    fill="none"
                    stroke="#2563eb"
                    stroke-width="2"
                    viewBox="0 0 24 24"
                  >
                    <path d="M12 20h9" />
                    <path
                      d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19.5 3 21l1.5-4L16.5 3.5z"
                    />
                  </svg>
                </button>
                <button
                  class="action-btn delete-btn"
                  @click.stop="delete_quiz_func(quiz)"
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
                  @click.stop="open_questions_modal(quiz)"
                >
                  Manage Questions
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>

  <div
    class="modal fade show modal-overlay"
    tabindex="-1"
    style="display: block"
    v-if="show_quiz_modal"
    @click="close_quiz_modal"
  >
    <div class="modal-dialog modal-dialog-centered" @click.stop>
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">
            {{ is_edit_quiz ? "Edit Quiz" : "Add Quiz" }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close"
            @click="close_quiz_modal"
          ></button>
        </div>

        <form @submit.prevent="submit_quiz_func">
          <div class="modal-body">
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="quizNameInput"
                v-model="quiz_form.quiz_name"
                placeholder="Quiz Name"
                required
              />
              <label for="quizNameInput" class="form-label">Quiz Name</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="date"
                class="form-control"
                id="quizDateInput"
                v-model="quiz_form.date_of_quiz"
                placeholder="Date of Quiz"
                required
              />
              <label for="quizDateInput" class="form-label">Date of Quiz</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="quizTimeInput"
                v-model="quiz_form.time_duration"
                placeholder="Time Duration"
                required
              />
              <label for="quizTimeInput" class="form-label"
                >Time Duration</label
              >
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="quizRemarksInput"
                v-model="quiz_form.remarks"
                placeholder="Remarks"
                required
              />
              <label for="quizRemarksInput" class="form-label">Remarks</label>
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="close_quiz_modal"
            >
              Cancel
            </button>
            <button type="submit" class="btn btn-primary">
              {{ is_edit_quiz ? "Save Changes" : "Add Quiz" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>

  <div
    class="modal fade show modal-overlay"
    tabindex="-1"
    style="display: block"
    v-if="show_questions_modal"
    @click="close_questions_modal"
  >
    <div class="modal-dialog modal-dialog-centered modal-xl" @click.stop>
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">
            Manage Questions for {{ current_quiz_name }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close"
            @click="close_questions_modal"
          ></button>
        </div>
        <div class="modal-body">
          <div class="mb-4 d-flex justify-content-between align-items-center">
            <span style="font-size: 1.1rem; font-weight: 600; color: #fff"
              >Questions List</span
            >
            <button
              class="btn btn-primary d-flex align-items-center"
              style="
                background: #7c3aed;
                border: none;
                border-radius: 0.7rem;
                font-weight: 600;
              "
              @click="add_question_func"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="18"
                height="18"
                fill="none"
                stroke="#fff"
                stroke-width="2"
                viewBox="0 0 24 24"
                style="margin-right: 0.5rem"
              >
                <circle cx="12" cy="12" r="10" />
                <path d="M12 8v8M8 12h8" />
              </svg>
              Add New Question
            </button>
          </div>
          <div
            class="question-list-wrapper"
            style="
              background: rgba(255, 255, 255, 0.05);
              border-radius: 0.75rem;
              padding: 1rem;
            "
          >
            <div
              class="row gx-3 question-list-header"
              style="
                font-size: 1rem;
                font-weight: 700;
                color: #c7d2fe;
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
                padding-bottom: 0.5rem;
                margin-bottom: 0.5rem;
              "
            >
              <div class="col-1">No.</div>
              <div class="col-5">Statement</div>
              <div class="col-3 text-start">Correct Answer</div>
              <div class="col-3 text-start">Actions</div>
            </div>
            <div
              v-for="(question, index) in questions"
              class="row gx-3 question-row align-items-center"
              style="
                border-bottom: 1px solid rgba(255, 255, 255, 0.04);
                padding: 0.7rem 0;
              "
            >
              <div class="col-1" style="color: #fff; font-weight: 500">
                {{ index + 1 }}
              </div>
              <div class="col-5" style="color: #fff; font-weight: 500">
                {{ question.question_statement }}
              </div>
              <div class="col-3" style="color: #e0e7ff">
                {{ question.correct_answer }}
              </div>
              <div class="col-3 d-flex gap-2">
                <button
                  class="action-btn edit-btn"
                  style="background: #e0e7ff; color: #2563eb"
                  @click="edit_question_func(question)"
                  title="Edit Question"
                >
                  <svg
                    width="24"
                    height="24"
                    fill="none"
                    stroke="#2563eb"
                    stroke-width="2"
                    viewBox="0 0 24 24"
                  >
                    <path d="M12 20h9" />
                    <path
                      d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19.5 3 21l1.5-4L16.5 3.5z"
                    />
                  </svg>
                </button>
                <button
                  class="action-btn delete-btn"
                  style="background: #fee2e2; color: #ef4444"
                  @click="delete_question_func(question)"
                  title="Delete Question"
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
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            @click="close_questions_modal"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  </div>

  <div
    class="modal fade show modal-overlay"
    tabindex="-1"
    style="display: block"
    v-if="show_question_modal"
    @click="close_question_modal"
  >
    <div class="modal-dialog modal-dialog-centered" @click.stop>
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">
            {{ is_edit_question ? "Edit Question" : "Add Question" }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close"
            @click="close_question_modal"
          ></button>
        </div>

        <form @submit.prevent="save_question_func">
          <div class="modal-body">
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="questionStatementInput"
                v-model="question_form.question_statement"
                placeholder="Question Statement"
                required
              />
              <label for="questionStatementInput" class="form-label"
                >Question Statement</label
              >
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="optionAInput"
                v-model="question_form.option_a"
                placeholder="Option A"
                required
              />
              <label for="optionAInput" class="form-label">Option A</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="optionBInput"
                v-model="question_form.option_b"
                placeholder="Option B"
                required
              />
              <label for="optionBInput" class="form-label">Option B</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="optionCInput"
                v-model="question_form.option_c"
                placeholder="Option C"
                required
              />
              <label for="optionCInput" class="form-label">Option C</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control"
                id="optionDInput"
                v-model="question_form.option_d"
                placeholder="Option D"
                required
              />
              <label for="optionDInput" class="form-label">Option D</label>
            </div>
            <div class="form-floating mb-3">
              <select
                class="form-select"
                id="correctAnswerInput"
                v-model="question_form.correct_answer"
                required
              >
                <option
                  v-for="(opt, idx) in current_options"
                  :key="idx"
                  :value="(idx + 1).toString()"
                  class="option"
                >
                  {{ opt || `Option ${String.fromCharCode(65 + idx)}` }}
                </option>
              </select>
              <label for="correctAnswerInput" class="form-label"
                >Correct Answer</label
              >
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="close_question_modal"
            >
              Cancel
            </button>
            <button type="submit" class="btn btn-primary">
              {{ is_edit_question ? "Save Changes" : "Add Question" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style>
.table-container {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  margin-block: 1.5rem;
  padding: 1.5rem;
  border-radius: 1rem;
  box-shadow: 0 0 25px rgba(128, 90, 213, 0.4);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.table-title {
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  text-align: center;
  margin-bottom: 1rem;
}

.table-wrapper {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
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

  tbody tr:hover {
    background-color: rgba(255, 255, 255, 0.1);
  }
}

.action-btn-container {
  display: flex;
  align-items: center;
  gap: 1rem;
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
  color: #fff;
  border: none;
  border-radius: 0.7rem;
  font-weight: 600;
}

.btn-primary:hover {
  background: #6d28d9;
}

input[type="date"]::-webkit-calendar-picker-indicator {
  filter: invert(1);
  cursor: pointer;
}
</style>
