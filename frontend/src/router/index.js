import { createRouter, createWebHistory } from "vue-router";
import login_signup from "../views/login_signup.vue";
import st_dashboard from "../views/st_dashboard.vue";
import quizPage from "../views/quizPage.vue";
import quizSummaryPage from "../views/quizSummaryPage.vue";
import adminDashboard from "../views/adminDashboard.vue";
import quizManagement from "../views/quizManagement.vue";
import manageStudents from "../views/manageStudents.vue";

const routes = [
  { path: "/", name: "login_signup", component: login_signup },
  {
    path: "/dashboard",
    name: "st_dashboard",
    component: st_dashboard,
  },
  {
    path: "/quiz/:quizId",
    name: "quizPage",
    component: quizPage,
  },
  {
    path: "/quiz-summary/:quizId",
    name: "quizSummaryPage",
    component: quizSummaryPage,
  },
  {
    path: "/admin-dashboard",
    name: "adminDashboard",
    component: adminDashboard,
  },
  {
    path: "/quiz-management/:chapterName",
    name: "quizManagement",
    component: quizManagement,
  },
  {
    path: "/manage-students",
    name: "manageStudents",
    component: manageStudents,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
