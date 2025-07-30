<script>
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  name: "adminList",
  data() {
    return {
      subjects: [],
      loading: false,
      expandedSubjects: new Set(),
      showChapterModal: false,
      isEditChapter: false,
      chapterForm: {
        chapter_name: "",
        chapter_description: "",
        subject_name: "",
      },
      originalChapterName: "",
      showSubjectModal: false,
      isEditSubject: false,
      subjectForm: {
        subject_name: "",
        subject_description: "",
      },
      originalSubjectName: "",
      toast: useToast(),
    };
  },
  methods: {
    toggleSubject(subjectName) {
      if (this.expandedSubjects.has(subjectName)) {
        this.expandedSubjects.delete(subjectName);
      } else {
        this.expandedSubjects.add(subjectName);
      }
    },
    handleEditChapter(chapter) {
      this.isEditChapter = true;
      this.chapterForm = {
        chapter_name: chapter.chapter_name,
        chapter_description: chapter.chapter_description || "",
        subject_name: chapter.subject_name || "",
      };
      this.originalChapterName = chapter.chapter_name;
      this.showChapterModal = true;
    },
    handleAddChapter(subjectName) {
      this.isEditChapter = false;
      this.chapterForm = {
        chapter_name: "",
        chapter_description: "",
        subject_name: subjectName || "",
      };
      this.originalChapterName = "";
      this.showChapterModal = true;
    },
    closeChapterModal() {
      this.showChapterModal = false;
    },
    handleAddSubject() {
      this.showSubjectModal = true;
      this.isEditSubject = false;
      this.subjectForm = {
        subject_name: "",
        subject_description: "",
      };
      this.originalSubjectName = "";
    },
    handleEditSubject(subject) {
      this.isEditSubject = true;
      this.subjectForm = {
        subject_name: subject.subject_name,
        subject_description: subject.subject_description || "",
      };
      this.originalSubjectName = subject.subject_name;
      this.showSubjectModal = true;
    },
    closeSubjectModal() {
      this.showSubjectModal = false;
    },

    async handleDeleteSubject(subjectName) {
      if (confirm(`Are you sure you want to delete subject: ${subjectName}?`)) {
        try {
          const token = localStorage.getItem("token");
          const response = await axios.delete(
            `http://127.0.0.1:5000/delete-subject/${encodeURIComponent(
              subjectName
            )}`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
          if (response.status === 200) {
            this.toast.success("Subject deleted successfully");
            this.$emit("data-updated");
            this.getSubjects();
          } else {
            this.toast.error("Failed to delete subject");
          }
        } catch (error) {
          console.error("Error deleting subject:", error);
          this.toast.error("Failed to delete subject");
        }
      }
    },

    async getSubjects() {
      this.loading = true;
      try {
        const token = localStorage.getItem("token");
        const response = await axios.get(
          "http://127.0.0.1:5000/fetch-details",
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
        this.subjects = response.data;
      } catch (error) {
        console.error("Error fetching details:", error);
      } finally {
        this.loading = false;
      }
    },

    async submitSubjectForm() {
      const token = localStorage.getItem("token");
      if (this.isEditSubject) {
        try {
          await axios.put(
            `http://127.0.0.1:5000/edit-subject/${encodeURIComponent(
              this.originalSubjectName
            )}`,
            this.subjectForm,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.getSubjects();
          this.toast.success("Subject updated successfully");
        } catch (error) {
          console.error("Error updating subject:", error);
          this.toast.error("Failed to update subject");
        }
      } else {
        try {
          await axios.post(
            `http://127.0.0.1:5000/add-subject`,
            this.subjectForm,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.getSubjects();
          this.toast.success("Subject added successfully");
        } catch (error) {
          this.toast.error("Failed to add subject");
        }
      }
      this.showSubjectModal = false;
      this.$emit("data-updated");
    },

    async submitChapterForm() {
      const token = localStorage.getItem("token");
      if (this.isEditChapter) {
        try {
          await axios.put(
            `http://127.0.0.1:5000/edit-chapter/${encodeURIComponent(
              this.originalChapterName
            )}`,
            this.chapterForm,
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.getSubjects();
          this.toast.success("Chapter updated successfully");
        } catch (error) {
          this.toast.error("Failed to update chapter");
        }
      } else {
        try {
          await axios.post(
            `http://127.0.0.1:5000/add-chapter`,
            {
              chapter_name: this.chapterForm.chapter_name,
              chapter_description: this.chapterForm.chapter_description,
              subject_name: this.chapterForm.subject_name,
            },
            {
              headers: { Authorization: `Bearer ${token}` },
            }
          );
          this.getSubjects();
          this.toast.success("Chapter added successfully");
        } catch (error) {
          this.toast.error("Failed to add chapter");
        }
      }
      this.showChapterModal = false;
      this.$emit("data-updated");
    },
    async handleDeleteChapter(chapter) {
      if (
        confirm(
          `Are you sure you want to delete chapter: ${chapter.chapter_name}?`
        )
      ) {
        try {
          const token = localStorage.getItem("token");
          const response = await axios.delete(
            `http://127.0.0.1:5000/delete-chapter/${encodeURIComponent(
              chapter.chapter_name
            )}`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );
          if (response.status === 200) {
            this.toast.success("Chapter deleted successfully");
            this.$emit("data-updated");
            this.getSubjects();
          } else {
            this.toast.error("Failed to delete chapter");
          }
        } catch (error) {
          console.error("Error deleting chapter:", error);
          this.toast.error("Failed to delete chapter");
        }
      }
    },

    handleManageQuizzes(chapterName) {
      this.$router.push(`/quiz-management/${chapterName}`);
    },
  },
  mounted() {
    this.getSubjects();
  },
};
</script>

<template>
  <div class="admin-list-container">
    <div class="admin-list-header">
      <h1 class="admin-title">Subjects and Chapters</h1>
      <div class="header-buttons">
        <button class="add-btn" @click.stop="handleAddSubject()">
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
          Add Subject
        </button>
      </div>
    </div>
    <div v-if="loading" class="loading">Loading...</div>
    <div v-else>
      <div
        v-for="(subject, idx) in subjects"
        :key="subject.subject_name"
        class="subject-block"
      >
        <div class="subject-row" @click="toggleSubject(subject.subject_name)">
          <span class="subject-svg">
            <svg
              width="24"
              height="24"
              viewBox="0 0 24 24"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
              stroke="#fff"
            >
              <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
              <g
                id="SVGRepo_tracerCarrier"
                stroke-linecap="round"
                stroke-linejoin="round"
              ></g>
              <g id="SVGRepo_iconCarrier">
                <path
                  d="M12 10.4V20M12 10.4C12 8.15979 12 7.03969 11.564 6.18404C11.1805 5.43139 10.5686 4.81947 9.81596 4.43597C8.96031 4 7.84021 4 5.6 4H4.6C4.03995 4 3.75992 4 3.54601 4.10899C3.35785 4.20487 3.20487 4.35785 3.10899 4.54601C3 4.75992 3 5.03995 3 5.6V16.4C3 16.9601 3 17.2401 3.10899 17.454C3.20487 17.6422 3.35785 17.7951 3.54601 17.891C3.75992 18 4.03995 18 4.6 18H7.54668C8.08687 18 8.35696 18 8.61814 18.0466C8.84995 18.0879 9.0761 18.1563 9.29191 18.2506C9.53504 18.3567 9.75977 18.5065 10.2092 18.8062L12 20M12 10.4C12 8.15979 12 7.03969 12.436 6.18404C12.8195 5.43139 13.4314 4.81947 14.184 4.43597C15.0397 4 16.1598 4 18.4 4H19.4C19.9601 4 20.2401 4 20.454 4.10899C20.6422 4.20487 20.7951 4.35785 20.891 4.54601C21 4.75992 21 5.03995 21 5.6V16.4C21 16.9601 21 17.2401 20.891 17.454C20.7951 17.6422 20.6422 17.7951 20.454 17.891C20.2401 18 19.9601 18 19.4 18H16.4533C15.9131 18 15.643 18 15.3819 18.0466C15.15 18.0879 14.9239 18.1563 14.7081 18.2506C14.465 18.3567 14.2402 18.5065 13.7908 18.8062L12 20"
                  stroke="#fff"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                ></path>
              </g>
            </svg>
          </span>
          <div class="subject-info">
            <div class="subject-name">{{ subject.subject_name }}</div>
            <div class="subject-chapter-count">
              {{ subject.number_of_chapters }} chapter<span
                v-if="subject.number_of_chapters !== 1"
                >s</span
              >
            </div>
          </div>
          <div class="subject-actions">
            <button
              class="action-btn edit-btn"
              @click.stop="handleEditSubject(subject)"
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
              @click.stop="handleDeleteSubject(subject.subject_name)"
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
          </div>
          <span class="subject-arrow">
            <svg
              v-if="expandedSubjects.has(subject.subject_name)"
              width="22"
              height="22"
              viewBox="0 0 20 20"
            >
              <path
                d="M6 12l4-4 4 4"
                stroke="#64748b"
                stroke-width="2.2"
                fill="none"
              />
            </svg>
            <svg v-else width="22" height="22" viewBox="0 0 20 20">
              <path
                d="M8 6l4 4-4 4"
                stroke="#64748b"
                stroke-width="2.2"
                fill="none"
              />
            </svg>
          </span>
        </div>
        <transition name="dropdown">
          <div
            v-if="expandedSubjects.has(subject.subject_name)"
            class="chapter-dropdown"
          >
            <div
              v-for="chapter in subject.chapters"
              :key="chapter.chapter_name"
              class="chapter-row"
            >
              <div class="chapter-info">
                <div class="chapter-name">{{ chapter.chapter_name }}</div>
                <div class="chapter-quiz-count">
                  {{ chapter.number_of_quiz }} quiz<span
                    v-if="chapter.number_of_quiz !== 1"
                    >zes</span
                  >
                </div>
              </div>
              <div class="chapter-actions">
                <button
                  class="action-btn edit-btn"
                  @click.stop="handleEditChapter(chapter)"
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
                  @click.stop="handleDeleteChapter(chapter)"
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
                  @click.stop="handleManageQuizzes(chapter.chapter_name)"
                >
                  Manage Quizzes
                </button>
              </div>
            </div>
            <button
              class="add-btn"
              @click.stop="handleAddChapter(subject.subject_name)"
            >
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
              Add Chapter
            </button>
          </div>
        </transition>
      </div>
    </div>

    <div
      class="modal fade show modal-overlay"
      tabindex="-1"
      style="display: block"
      v-if="showChapterModal"
    >
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content bg-dark text-light">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ isEditChapter ? "Edit Chapter" : "Add Chapter" }}
            </h5>
            <button
              type="button"
              class="btn-close btn-close-white"
              @click="closeChapterModal"
            ></button>
          </div>
          <form @submit.prevent="submitChapterForm">
            <div class="modal-body">
              <div class="form-floating mb-3">
                <input
                  type="text"
                  class="form-control"
                  id="chapterNameInput"
                  v-model="chapterForm.chapter_name"
                  placeholder="Chapter Name"
                  required
                />
                <label class="form-label" for="chapterNameInput"
                  >Chapter Name</label
                >
              </div>
              <div class="form-floating mb-3">
                <textarea
                  class="form-control text-area"
                  id="chapterDescInput"
                  v-model="chapterForm.chapter_description"
                  placeholder="Chapter Description"
                  style="height: 80px"
                ></textarea>
                <label class="form-label" for="chapterDescInput"
                  >Chapter Description</label
                >
              </div>
            </div>
            <div class="modal-footer">
              <button
                type="button"
                class="btn btn-secondary"
                @click="closeChapterModal"
              >
                Cancel
              </button>
              <button type="submit" class="btn btn-primary">
                {{ isEditChapter ? "Save Changes" : "Add Chapter" }}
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
      v-if="showSubjectModal"
    >
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content bg-dark text-light">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ isEditSubject ? "Edit Subject" : "Add Subject" }}
            </h5>
            <button
              type="button"
              class="btn-close btn-close-white"
              @click="closeSubjectModal"
            ></button>
          </div>
          <form @submit.prevent="submitSubjectForm">
            <div class="modal-body">
              <div class="form-floating mb-3">
                <input
                  type="text"
                  class="form-control"
                  id="subjectNameInput"
                  v-model="subjectForm.subject_name"
                  placeholder="Subject Name"
                  required
                />
                <label class="form-label" for="subjectNameInput"
                  >Subject Name</label
                >
              </div>
              <div class="form-floating mb-3">
                <textarea
                  class="form-control text-area"
                  id="subjectDescInput"
                  v-model="subjectForm.subject_description"
                  placeholder="Subject Description"
                  style="height: 80px"
                ></textarea>
                <label class="form-label" for="subjectDescInput"
                  >Subject Description</label
                >
              </div>
            </div>
            <div class="modal-footer">
              <button
                type="button"
                class="btn btn-secondary"
                @click="closeSubjectModal"
              >
                Cancel
              </button>
              <button type="submit" class="btn btn-primary">
                {{ isEditSubject ? "Save Changes" : "Add Subject" }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.admin-list-container {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  padding: 1.5rem;
  position: relative;
}

.admin-title {
  font-size: 2.1rem;
  font-weight: 700;
  color: #ffffff;
}

.admin-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.subject-block {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border-radius: 1.1rem;
  box-shadow: 0 2px 16px 0 rgba(30, 41, 59, 0.07);
  margin-bottom: 2.2rem;
  padding: 0 2.2rem 0.5rem 2.2rem;
}
.subject-row {
  display: flex;
  align-items: center;
  gap: 1.2rem;
  padding: 1.5rem 0 1.1rem 0;
  cursor: pointer;
  transition: background 0.18s;
}

.subject-actions {
  display: flex;
  gap: 0.7rem;
  align-items: center;
}

.subject-svg {
  display: flex;
  align-items: center;
  justify-content: center;
}
.subject-info {
  display: flex;
  flex-direction: column;
  flex: 1;
}
.subject-name {
  font-size: 1.25rem;
  font-weight: 700;
}
.subject-chapter-count {
  font-size: 1.05rem;
  color: #64748b;
  margin-top: 0.18rem;
  font-weight: 500;
}
.subject-arrow {
  display: flex;
  align-items: center;
  margin-left: auto;
}
.chapter-dropdown {
  padding-left: 3.2rem;
  padding-bottom: 0.7rem;
}
.chapter-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.1rem;
}
.chapter-info {
  display: flex;
  flex-direction: column;
}
.chapter-name {
  font-size: 1.13rem;
  font-weight: 600;
}
.chapter-quiz-count {
  font-size: 1.01rem;
  color: #64748b;
  margin-top: 0.18rem;
}
.chapter-actions {
  display: flex;
  gap: 0.7rem;
  align-items: center;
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

.add-btn {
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
.add-btn:hover {
  background: #c7d2fe;
}
.subject-divider {
  border-bottom: 1.5px solid #e5e7eb;
  margin: 0.5rem 0 0 0;
}
.loading {
  text-align: center;
  color: #64748b;
  font-size: 1.2rem;
  margin-top: 2rem;
}

.form-floating > .form-control:focus ~ label::after,
.form-floating > .form-control:not(:placeholder-shown) ~ label::after {
  background: transparent !important;
}
</style>
