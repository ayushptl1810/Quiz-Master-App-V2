<script>
import axios from "axios";
import { useToast } from "vue-toastification";

export default {
  data() {
    return {
      email: "",
      password: "",
      isLoading: false,
      showPassword: false,
    };
  },

  props: {
    switchPage: {
      type: Function,
      required: true,
    },
  },

  setup() {
    const toast = useToast();
    return { toast };
  },

  methods: {
    async login(e) {
      // Prevent default form submission
      e.preventDefault();

      // Validate inputs
      if (!this.email || !this.password) {
        this.toast.error("Please enter both email and password");
        return;
      }

      this.isLoading = true;
      try {
        const response = await axios.post(
          "http://127.0.0.1:5000/login",
          {
            email: this.email,
            password: this.password,
          },
          {
            headers: {
              "Content-Type": "application/json",
            },
          }
        );
        console.log("Login successful:", response.data);
        localStorage.setItem("token", response.data.token);

        this.toast.success("Login successful! Redirecting...");

        this.$router.push("/dashboard");
      } catch (error) {
        try {
          const response = await axios.post(
            "http://127.0.0.1:5000/admin-login",
            {
              email: this.email,
              password: this.password,
            },
            {
              headers: {
                "Content-Type": "application/json",
              },
            }
          );
          console.log("Admin login successful:", response.data);
          localStorage.setItem("token", response.data.token);

          this.toast.success("Admin login successful! Redirecting...");
          this.$router.push("/admin-dashboard");
        } catch (error) {
          console.error(
            "Admin login failed:",
            error.response?.data || error.message
          );
          this.toast.error("Invalid email or password");
        }
      } finally {
        this.isLoading = false;
      }
    },

    handleSwitchPage(e) {
      // Prevent form submission when clicking the switch button
      e.preventDefault();
      this.switchPage();
    },
  },

  mounted() {
    console.log("Component is mounted, DOM is ready");
  },
};
</script>

<template>
  <div class="container-fluid bg-color">
    <div class="row">
      <div class="col-6">
        <img src="../assets/right.png" alt="login" class="img-fluid" />
      </div>
      <div
        class="col-6 d-flex justify-content-center align-items-center vh-100"
      >
        <div class="w-75 text-start">
          <p>Login to your account</p>
          <h1>Welcome back!</h1>
          <p>Enter your details</p>
          <form @submit.prevent="login">
            <label class="form-label mt-3" for="email">Email</label>
            <div class="input-icon-wrapper">
              <input
                v-model="email"
                class="form-control"
                type="email"
                id="email"
                placeholder="Enter your email"
                :disabled="isLoading"
              />
              <span class="input-icon">
                <svg
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <path
                    d="M4 18L9 12M20 18L15 12M3 8L10.225 12.8166C10.8665 13.2443 11.1872 13.4582 11.5339 13.5412C11.8403 13.6147 12.1597 13.6147 12.4661 13.5412C12.8128 13.4582 13.1335 13.2443 13.775 12.8166L21 8M6.2 19H17.8C18.9201 19 19.4802 19 19.908 18.782C20.2843 18.5903 20.5903 18.2843 20.782 17.908C21 17.4802 21 16.9201 21 15.8V8.2C21 7.0799 21 6.51984 20.782 6.09202C20.5903 5.71569 20.2843 5.40973 19.908 5.21799C19.4802 5 18.9201 5 17.8 5H6.2C5.0799 5 4.51984 5 4.09202 5.21799C3.71569 5.40973 3.40973 5.71569 3.21799 6.09202C3 6.51984 3 7.07989 3 8.2V15.8C3 16.9201 3 17.4802 3.21799 17.908C3.40973 18.2843 3.71569 18.5903 4.09202 18.782C4.51984 19 5.07989 19 6.2 19Z"
                    stroke="#888"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </span>
            </div>

            <label class="form-label mt-3" for="password">Password</label>
            <div class="input-icon-wrapper">
              <input
                v-model="password"
                class="form-control"
                :type="showPassword ? 'text' : 'password'"
                id="password"
                placeholder="Enter your password"
                :disabled="isLoading"
              />
              <span class="input-icon">
                <svg
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <path
                    d="M7 10.0288C7.47142 10 8.05259 10 8.8 10H15.2C15.9474 10 16.5286 10 17 10.0288M7 10.0288C6.41168 10.0647 5.99429 10.1455 5.63803 10.327C5.07354 10.6146 4.6146 11.0735 4.32698 11.638C4 12.2798 4 13.1198 4 14.8V16.2C4 17.8802 4 18.7202 4.32698 19.362C4.6146 19.9265 5.07354 20.3854 5.63803 20.673C6.27976 21 7.11984 21 8.8 21H15.2C16.8802 21 17.7202 21 18.362 20.673C18.9265 20.3854 19.3854 19.9265 19.673 19.362C20 18.7202 20 17.8802 20 16.2V14.8C20 13.1198 20 12.2798 19.673 11.638C19.3854 11.0735 18.9265 10.6146 18.362 10.327C18.0057 10.1455 17.5883 10.0647 17 10.0288M7 10.0288V8C7 5.23858 9.23858 3 12 3C14.7614 3 17 5.23858 17 8V10.0288"
                    stroke="#888"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </span>
              <span
                class="input-icon password-toggle"
                @click.stop="showPassword = !showPassword"
                style="z-index: 10"
              >
                <svg
                  v-if="!showPassword"
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                  <g
                    id="SVGRepo_tracerCarrier"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  ></g>
                  <g id="SVGRepo_iconCarrier">
                    <path
                      d="M15.0007 12C15.0007 13.6569 13.6576 15 12.0007 15C10.3439 15 9.00073 13.6569 9.00073 12C9.00073 10.3431 10.3439 9 12.0007 9C13.6576 9 15.0007 10.3431 15.0007 12Z"
                      stroke="#888"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    ></path>
                    <path
                      d="M12.0012 5C7.52354 5 3.73326 7.94288 2.45898 12C3.73324 16.0571 7.52354 19 12.0012 19C16.4788 19 20.2691 16.0571 21.5434 12C20.2691 7.94291 16.4788 5 12.0012 5Z"
                      stroke="#888"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    ></path>
                  </g>
                </svg>
                <svg
                  v-else
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                  stroke="#888"
                >
                  <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                  <g
                    id="SVGRepo_tracerCarrier"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  ></g>
                  <g id="SVGRepo_iconCarrier">
                    <path
                      d="M2.99902 3L20.999 21M9.8433 9.91364C9.32066 10.4536 8.99902 11.1892 8.99902 12C8.99902 13.6569 10.3422 15 11.999 15C12.8215 15 13.5667 14.669 14.1086 14.133M6.49902 6.64715C4.59972 7.90034 3.15305 9.78394 2.45703 12C3.73128 16.0571 7.52159 19 11.9992 19C13.9881 19 15.8414 18.4194 17.3988 17.4184M10.999 5.04939C11.328 5.01673 11.6617 5 11.9992 5C16.4769 5 20.2672 7.94291 21.5414 12C21.2607 12.894 20.8577 13.7338 20.3522 14.5"
                      stroke="#888"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    ></path>
                  </g>
                </svg>
              </span>
            </div>

            <div class="button-group d-flex justify-content-between">
              <button
                class="btn btn-primary mt-3"
                @click="login"
                :disabled="isLoading"
              >
                <span
                  v-if="isLoading"
                  class="spinner-border spinner-border-sm me-2"
                  role="status"
                  aria-hidden="true"
                ></span>
                {{ isLoading ? "Logging in..." : "Login" }}
              </button>
              <button
                class="btn btn-primary mt-3"
                @click="handleSwitchPage"
                :disabled="isLoading"
              >
                Go to Register
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.container-fluid {
  padding-left: 0;
}

.bg-color {
  background: linear-gradient(to bottom, #020b19, #071a45, #0a1f61);
  color: white;
}

p,
.form-label {
  color: #cfcfcf;
}

.form-control {
  background: linear-gradient(
    to bottom,
    rgba(7, 0, 55, 0.8),
    rgba(11, 0, 80, 0.8)
  );
  border: 1px solid white;
  color: white;
  padding: 1rem;
  border-radius: 0.75rem;
}

input::placeholder {
  color: #888888;
}

input:focus {
  animation: focus-animation 0.5s ease-in-out forwards;
}

.input-icon-wrapper {
  position: relative;
  width: 100%;

  input {
    width: 100%;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
  }
}

.input-icon {
  position: absolute;
  top: 50%;
  left: 0.75rem;
  transform: translateY(-50%);
  pointer-events: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #888;
}

.btn-primary {
  background-color: #020202;
  border: none;
  color: white;
  padding-inline: 2rem;
}

.btn-primary:hover {
  background-color: #201f1f;
  border: none;
  color: white;
}

@keyframes focus-animation {
  from {
    box-shadow: none;
  }
  to {
    box-shadow: 0 0 5px 2px #a3c9f1, 0 0 10px 4px #6b9de8;
  }
}

.input-icon.password-toggle {
  left: auto;
  right: 0.75rem;
  cursor: pointer;
  z-index: 10;
  pointer-events: auto;
}
</style>
