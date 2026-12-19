import { createApp } from "vue";
import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap/dist/js/bootstrap.bundle.min.js";
import axios from "axios";
import Toast, { useToast } from "vue-toastification";
import "vue-toastification/dist/index.css";
import App from "./App.vue";
import router from "./router";

const app = createApp(App);

const toastOptions = {
  position: "top-right",
  timeout: 3000,
  closeOnClick: true,
  pauseOnFocusLoss: true,
  pauseOnHover: true,
  draggable: true,
  draggablePercent: 0.6,
  showCloseButtonOnHover: false,
  hideProgressBar: false,
  closeButton: "button",
  icon: true,
  rtl: false,
};

app.use(Toast, toastOptions);

// expired/invalid token -> clear it and send back to login (failed logins also 401, so skip those)
axios.interceptors.response.use(
  (res) => res,
  (err) => {
    const url = err.config?.url || "";
    const isLogin = url.endsWith("/login") || url.endsWith("/admin-login");
    if (err.response?.status === 401 && !isLogin && localStorage.getItem("token")) {
      localStorage.removeItem("token");
      useToast().error("Session expired, please log in again");
      router.push("/");
    }
    return Promise.reject(err);
  }
);
app.use(router);
app.mount("#app");
