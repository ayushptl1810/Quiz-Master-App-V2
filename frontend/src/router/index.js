import { createRouter, createWebHistory } from "vue-router";
import login_signup from "../views/login_signup.vue";

const routes = [{ path: "/", name: login_signup, component: login_signup }];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
