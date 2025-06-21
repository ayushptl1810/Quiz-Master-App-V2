import { createRouter, createWebHistory } from "vue-router";
import login_signup from "../views/login_signup.vue";
import st_dashboard from "../views/st_dashboard.vue";

const routes = [
  { path: "/", name: "login_signup", component: login_signup },
  {
    path: "/dashboard",
    name: "st_dashboard",
    component: st_dashboard,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
