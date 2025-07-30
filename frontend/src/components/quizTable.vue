<script>
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "quizTable",
  props: {
    chapterName: {
      type: String,
      required: true,
    },
  },
  data() {
    return {
      quizList: [],
      showQuizModal: false,
      isEditQuiz: false,
      quizForm: {
        quiz_name: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      },
      showQuestionsModal: false,
      questions: [],
      toast: useToast(),
      showQuestionModal: false,
      isEditQuestion: false,
      questionForm: {
        question_statement: "",
        option_a: "",
        option_b: "",
        option_c: "",
        option_d: "",
        correct_answer: "",
      },
      originalQuestionId: "",
      currentQuizName: "",
      currentOptions: [],
    };
  },
  methods: {
    handleEditQuiz(quiz) {
      this.isEditQuiz = true;
      this.quizForm = {
        quiz_name: quiz.quiz_name,
        date_of_quiz: quiz.date_of_quiz || "",
        time_duration: quiz.time_duration || "",
        remarks: quiz.remarks || "",
      };
      this.originalQuizName = quiz.quiz_name;
      this.showQuizModal = true;
    },

    closeQuizModal() {
      this.showQuizModal = false;
      this.isEditQuiz = false;
      this.quizForm = {
        quiz_name: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      };
      this.originalQuizName = "";
    },

    closeQuestionsModal() {
      this.showQuestionsModal = false;
    },
    handleAddQuestion() {
      this.isEditQuestion = false;
      this.questionForm = {
        question_statement: "",
        option_a: "",
        option_b: "",
        option_c: "",
        option_d: "",
        correct_answer: "1",
      };
      this.currentOptions = ["", "", "", ""];
      this.showQuestionModal = true;
    },
    handleEditQuestion(question) {
      this.isEditQuestion = true;

      this.currentOptions = [
        question.option_a,
        question.option_b,
        question.option_c,
        question.option_d,
      ];

      let correctAnswerIndex = "1";
      if (question.correct_answer === question.option_a) {
        correctAnswerIndex = "1";
      } else if (question.correct_answer === question.option_b) {
        correctAnswerIndex = "2";
      } else if (question.correct_answer === question.option_c) {
        correctAnswerIndex = "3";
      } else if (question.correct_answer === question.option_d) {
        correctAnswerIndex = "4";
      }

      this.questionForm = {
        question_statement: question.question_statement,
        option_a: question.option_a,
        option_b: question.option_b,
        option_c: question.option_c,
        option_d: question.option_d,
        correct_answer: correctAnswerIndex,
      };

      this.originalQuestionId = question.question_id;
      this.showQuestionModal = true;
    },

    closeQuestionModal() {
      this.isEditQuestion = false;
      this.showQuestionModal = false;
    },

    openQuestionsModal(quiz) {
      this.currentQuizName = quiz.quiz_name;
      this.fetchQuestionsList(this.currentQuizName);
      this.showQuestionsModal = true;
    },

    async handleDeleteQuestion(question) {
      if (confirm(`Delete question: ${question.question_statement}?`)) {
        try {
          const token = localStorage.getItem("token");
          const response = await axios.delete(
            `http://127.0.0.1:5000/delete-question/${question.question_id}`,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Question deleted successfully");
          await this.fetchQuestionsList(this.currentQuizName);
        } catch (error) {
          this.toast.error("Failed to delete question");
        }
      }
    },

    async handleDeleteQuiz(quiz) {
      if (confirm(`Are you sure you want to delete quiz: ${quiz.quiz_name}?`)) {
        try {
          const token = localStorage.getItem("token");
          const response = await axios.delete(
            `http://127.0.0.1:5000/delete-quiz/${encodeURIComponent(
              quiz.quiz_name
            )}`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
          if (response.status === 200) {
            this.toast.success("Quiz deleted successfully");
            this.fetchQuizList();
          } else {
            this.toast.error("Failed to delete quiz");
          }
        } catch (error) {
          console.error("Error deleting quiz:", error);
          this.toast.error("Failed to delete quiz");
        }
      }
    },

    async submitQuestionForm() {
      const token = localStorage.getItem("token");

      const correctAnswerMap = { 1: "A", 2: "B", 3: "C", 4: "D" };
      const correctAnswerLetter =
        correctAnswerMap[this.questionForm.correct_answer];

      const questionData = {
        question_statement: this.questionForm.question_statement,
        options: [
          this.questionForm.option_a,
          this.questionForm.option_b,
          this.questionForm.option_c,
          this.questionForm.option_d,
        ],
        correct_answer: correctAnswerLetter,
        quiz_name: this.currentQuizName,
      };

      try {
        if (this.isEditQuestion) {
          await axios.put(
            `http://127.0.0.1:5000/update-question/${this.originalQuestionId}`,
            questionData,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Question updated successfully");
        } else {
          await axios.post(`http://127.0.0.1:5000/add-question`, questionData, {
            headers: { Authorization: `Bearer ${token}` },
          });
          this.toast.success("Question added successfully");
        }
        this.showQuestionModal = false;
        this.fetchQuestionsList(this.currentQuizName);
      } catch (error) {
        this.toast.error("Failed to save question");
      }
    },

    async fetchQuestionsList(quizName) {
      try {
        const token = localStorage.getItem("token");
        const response = await fetch(
          `http://127.0.0.1:5000/fetch_questions/${encodeURIComponent(
            quizName
          )}`,
          {
            method: "GET",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );
        const data = await response.json();
        this.questions = data.questions;
      } catch (error) {
        console.error("Error fetching questions:", error);
        this.toast.error("Failed to fetch questions");
      }
    },

    async submitQuizForm() {
      const token = localStorage.getItem("token");
      try {
        if (this.isEditQuiz) {
          await axios.put(
            `http://127.0.0.1:5000/edit-quiz/${encodeURIComponent(
              this.originalQuizName
            )}`,
            {
              quiz_name: this.quizForm.quiz_name,
              date_of_quiz: this.quizForm.date_of_quiz,
              time_duration: this.quizForm.time_duration,
              remarks: this.quizForm.remarks,
              chapter_name: this.chapterName,
            },
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Quiz updated successfully");
        } else {
          await axios.post(
            `http://127.0.0.1:5000/add-quiz`,
            {
              quiz_name: this.quizForm.quiz_name,
              date_of_quiz: this.quizForm.date_of_quiz,
              time_duration: this.quizForm.time_duration,
              remarks: this.quizForm.remarks,
              chapter_name: this.chapterName,
            },
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.toast.success("Quiz added successfully");
        }
        this.showQuizModal = false;
        this.fetchQuizList();
      } catch (error) {
        this.toast.error("Failed to save quiz");
      }
    },

    async fetchQuizList() {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/");
      }

      const response = await fetch(
        `http://127.0.0.1:5000/quiz-management/${encodeURIComponent(
          this.chapterName
        )}`,
        {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) throw new Error("Failed to fetch quiz list");
      const data = await response.json();
      this.quizList = data.quiz_list;
      console.log(this.quizList);
    },
  },

  mounted() {
    this.fetchQuizList();
  },
};
</script>

<template>
  <div class="quiz-table-container">
    <div class="quiz-table-header">
      <h3 v-if="quizList.length > 0" class="quiz-table-title">
        {{ quizList[0].subject_name }} - {{ chapterName }}
      </h3>
      <h3 v-else class="quiz-table-title">
        {{ chapterName }}
      </h3>
      <button class="add-quiz-btn" @click.stop="showQuizModal = true">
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
          <tr v-for="quiz in quizList" :key="quiz.quiz_id">
            <td>{{ quiz.quiz_name }}</td>
            <td>{{ quiz.total_questions }}</td>
            <td>{{ quiz.date_of_quiz }}</td>
            <td>{{ quiz.time_duration }}</td>
            <td>{{ quiz.remarks }}</td>
            <td>
              <div class="action-btn-container">
                <button
                  class="action-btn edit-btn"
                  @click.stop="handleEditQuiz(quiz)"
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
                  @click.stop="handleDeleteQuiz(quiz)"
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
                  @click.stop="openQuestionsModal(quiz)"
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
    v-if="showQuizModal"
    @click="closeQuizModal"
  >
    <div class="modal-dialog modal-dialog-centered" @click.stop>
      <div class="modal-content modal-content">
        <div class="modal-header modal-header">
          <h5 class="modal-title modal-title">
            {{ isEditQuiz ? "Edit Quiz" : "Add Quiz" }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close-white btn-close"
            @click="closeQuizModal"
          ></button>
        </div>

        <form @submit.prevent="submitQuizForm">
          <div class="modal-body modal-body">
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="quizNameInput"
                v-model="quizForm.quiz_name"
                placeholder="Quiz Name"
                required
              />
              <label for="quizNameInput" class="form-label">Quiz Name</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="date"
                class="form-control form-control"
                id="quizDateInput"
                v-model="quizForm.date_of_quiz"
                placeholder="Date of Quiz"
                required
              />
              <label for="quizDateInput" class="form-label">Date of Quiz</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="quizTimeInput"
                v-model="quizForm.time_duration"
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
                class="form-control form-control"
                id="quizRemarksInput"
                v-model="quizForm.remarks"
                placeholder="Remarks"
                required
              />
              <label for="quizRemarksInput" class="form-label">Remarks</label>
            </div>
          </div>
          <div class="modal-footer modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="closeQuizModal"
            >
              Cancel
            </button>
            <button type="submit" class="btn btn-primary">
              {{ isEditQuiz ? "Save Changes" : "Add Quiz" }}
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
    v-if="showQuestionsModal"
    @click="closeQuestionsModal"
  >
    <div class="modal-dialog modal-dialog-centered modal-xl" @click.stop>
      <div class="modal-content modal-content">
        <div class="modal-header modal-header">
          <h5 class="modal-title modal-title">
            Manage Questions for {{ currentQuizName }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close-white btn-close"
            @click="closeQuestionsModal"
          ></button>
        </div>
        <div class="modal-body modal-body">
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
              @click="handleAddQuestion"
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
                  @click="handleEditQuestion(question)"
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
                  @click="handleDeleteQuestion(question)"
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
        <div class="modal-footer modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            @click="closeQuestionsModal"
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
    v-if="showQuestionModal"
    @click="closeQuestionModal"
  >
    <div class="modal-dialog modal-dialog-centered" @click.stop>
      <div class="modal-content modal-content">
        <div class="modal-header modal-header">
          <h5 class="modal-title modal-title">
            {{ isEditQuestion ? "Edit Question" : "Add Question" }}
          </h5>
          <button
            type="button"
            class="btn-close btn-close-white btn-close"
            @click="closeQuestionModal"
          ></button>
        </div>

        <form @submit.prevent="submitQuestionForm">
          <div class="modal-body modal-body">
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="questionStatementInput"
                v-model="questionForm.question_statement"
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
                class="form-control form-control"
                id="optionAInput"
                v-model="questionForm.option_a"
                placeholder="Option A"
                required
              />
              <label for="optionAInput" class="form-label">Option A</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="optionBInput"
                v-model="questionForm.option_b"
                placeholder="Option B"
                required
              />
              <label for="optionBInput" class="form-label">Option B</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="optionCInput"
                v-model="questionForm.option_c"
                placeholder="Option C"
                required
              />
              <label for="optionCInput" class="form-label">Option C</label>
            </div>
            <div class="form-floating mb-3">
              <input
                type="text"
                class="form-control form-control"
                id="optionDInput"
                v-model="questionForm.option_d"
                placeholder="Option D"
                required
              />
              <label for="optionDInput" class="form-label">Option D</label>
            </div>
            <div class="form-floating mb-3">
              <select
                class="form-select form-select"
                id="correctAnswerInput"
                v-model="questionForm.correct_answer"
                required
              >
                <option
                  v-for="(opt, idx) in currentOptions"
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
          <div class="modal-footer modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="closeQuestionModal"
            >
              Cancel
            </button>
            <button type="submit" class="btn btn-primary">
              {{ isEditQuestion ? "Save Changes" : "Add Question" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style>
.quiz-table-container {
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
.quiz-table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}
.quiz-table-title {
  color: #fff;
  font-size: 1.5rem;
  font-weight: 600;
  text-align: center;
  margin-bottom: 1rem;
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
.edit-btn {
  background: #e0e7ff;
  color: #2563eb;
}
.edit-btn:hover {
  background: #c7d2fe;
}
.delete-btn {
  background: #fee2e2;
  color: #ef4444;
}
.delete-btn:hover {
  background: #fecaca;
}
.manage-btn {
  background: #7c3aed;
  color: #fff;
  padding: 0.38rem 1.2rem;
  font-weight: 600;
  margin-left: 0.5rem;
}
.manage-btn:hover {
  background: #6d28d9;
}
.add-quiz-btn {
  margin-top: 0.7rem;
  background: #e0e7ff;
  color: #2563eb;
  border: none;
  border-radius: 0.7rem;
  padding: 0.5rem 1.2rem;
  font-size: 1.05rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: background 0.18s;
}
.add-quiz-btn:hover {
  background: #c7d2fe;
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
