<script>
import axios from "axios";

export default {
  data() {
    return {
      email: "",
      username: "",
      password: "",
      confirm_password: "",
      full_name: "",
      qualification: "",
      date_of_birth: "",
    };
  },

  props: {
    switchPage: {
      type: Function,
      required: true,
    },
  },

  methods: {
    async register() {
      try {
        const response = await axios.post("http://localhost:5000/register", {
          email: this.email,
          username: this.username,
          password: this.password,
          confirm_password: this.confirm_password,
          full_name: this.full_name,
          qualification: this.qualification,
          date_of_birth: this.date_of_birth,
        });
        console.log("Registration successful:", response.data);
      } catch (error) {
        console.error(
          "Registration failed:",
          error.response?.data || error.message
        );
      }
    },
  },

  mounted() {
    console.log("Register component mounted");
  },
};
</script>

<template>
  <div class="container-fluid bg-color">
    <div class="row">
      <div
        class="col-6 d-flex justify-content-center align-items-center vh-100"
      >
        <div class="w-75 text-start">
          <h1>Create your account</h1>
          <p>Fill in your details below</p>
          <form @submit.prevent="register">
            <div class="d-flex gap-5 mt-3">
              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="full_name">Full Name</label>
                <div class="input-icon-wrapper">
                  <input
                    v-model="full_name"
                    class="form-control"
                    type="text"
                    id="full_name"
                    placeholder="Enter your full name"
                    required
                  />
                  <span class="input-icon">
                    <svg
                      width="24"
                      height="24"
                      viewBox="0 0 30 30"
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
                          d="M16 15.503A5.041 5.041 0 1 0 16 5.42a5.041 5.041 0 0 0 0 10.083zm0 2.215c-6.703 0-11 3.699-11 5.5v3.363h22v-3.363c0-2.178-4.068-5.5-11-5.5z"
                          stroke="#888"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        ></path>
                      </g>
                    </svg>
                  </span>
                </div>
              </div>

              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="username">Username</label>
                <div class="input-icon-wrapper">
                  <input
                    v-model="username"
                    class="form-control"
                    type="text"
                    id="username"
                    placeholder="Choose a username"
                    required
                  />
                  <span class="input-icon">
                    <svg
                      width="24"
                      height="24"
                      viewBox="0 0 30 30"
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
                          d="M16 15.503A5.041 5.041 0 1 0 16 5.42a5.041 5.041 0 0 0 0 10.083zm0 2.215c-6.703 0-11 3.699-11 5.5v3.363h22v-3.363c0-2.178-4.068-5.5-11-5.5z"
                          stroke="#888"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        ></path>
                      </g>
                    </svg>
                  </span>
                </div>
              </div>
            </div>

            <label class="form-label mt-4" for="email">Email</label>
            <div class="input-icon-wrapper">
              <input
                v-model="email"
                class="form-control"
                type="email"
                id="email"
                placeholder="Enter your email"
                required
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

            <div class="d-flex gap-5 mt-3">
              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="password">Password</label>
                <div class="input-icon-wrapper">
                  <input
                    v-model="password"
                    class="form-control"
                    type="password"
                    id="password"
                    placeholder="Enter your password"
                    required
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
                </div>
              </div>

              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="confirm_password"
                  >Confirm Password</label
                >
                <div class="input-icon-wrapper">
                  <input
                    v-model="confirm_password"
                    class="form-control"
                    type="password"
                    id="confirm_password"
                    placeholder="Confirm your password"
                    required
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
                </div>
              </div>
            </div>

            <div class="d-flex gap-5 mt-3">
              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="qualification"
                  >Qualification</label
                >
                <div class="input-icon-wrapper">
                  <input
                    v-model="qualification"
                    class="form-control"
                    type="text"
                    id="qualification"
                    placeholder="Enter your qualification"
                    required
                  />
                  <span class="input-icon">
                    <svg
                      width="24"
                      height="24"
                      viewBox="0 0 50 50"
                      fill="none"
                      xmlns="http://www.w3.org/2000/svg"
                      stroke="#ffffff"
                    >
                      <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                      <g
                        id="SVGRepo_tracerCarrier"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke="#CCCCCC"
                        stroke-width="1.9200000000000004"
                      ></g>
                      <g id="SVGRepo_iconCarrier">
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M28 17C27.4477 17 27 16.5523 27 16V8H14C12.8954 8 12 8.89543 12 10V38C12 39.1046 12.8954 40 14 40H34C35.1046 40 36 39.1046 36 38V17H28ZM38 16V38C38 40.2091 36.2091 42 34 42H14C11.7909 42 10 40.2091 10 38V10C10 7.79086 11.7909 6 14 6H28L38 16ZM29 9.82843L34.1716 15H29V9.82843Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M14 33C14 32.4477 14.4477 32 15 32L33 32C33.5523 32 34 32.4477 34 33C34 33.5523 33.5523 34 33 34L15 34C14.4477 34 14 33.5523 14 33Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M14 37C14 36.4477 14.4477 36 15 36H27C27.5523 36 28 36.4477 28 37C28 37.5523 27.5523 38 27 38H15C14.4477 38 14 37.5523 14 37Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M20 16C20.4037 16 20.7678 16.2427 20.9231 16.6154L25.9231 28.6154C26.1355 29.1252 25.8944 29.7107 25.3846 29.9231C24.8748 30.1355 24.2894 29.8944 24.0769 29.3846L20 19.6L15.9231 29.3846C15.7107 29.8944 15.1252 30.1355 14.6154 29.9231C14.1056 29.7107 13.8645 29.1252 14.0769 28.6154L19.0769 16.6154C19.2322 16.2427 19.5963 16 20 16Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M16 25H24V27H16V25Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M30 22C30.5523 22 31 22.4477 31 23L31 29C31 29.5523 30.5523 30 30 30C29.4477 30 29 29.5523 29 29L29 23C29 22.4477 29.4477 22 30 22Z"
                          fill="#333333"
                        ></path>
                        <path
                          fill-rule="evenodd"
                          clip-rule="evenodd"
                          d="M26 26C26 25.4477 26.4477 25 27 25L33 25C33.5523 25 34 25.4477 34 26C34 26.5523 33.5523 27 33 27L27 27C26.4477 27 26 26.5523 26 26Z"
                          fill="#333333"
                        ></path>
                      </g>
                    </svg>
                  </span>
                </div>
              </div>

              <div class="input-icon-wrapper">
                <label class="form-label mt-3" for="date_of_birth"
                  >Date of Birth</label
                >
                <div class="input-icon-wrapper">
                  <input
                    v-model="date_of_birth"
                    class="form-control"
                    type="date"
                    id="date_of_birth"
                    required
                  />
                  <span class="input-icon">
                    <svg
                      width="24"
                      height="24"
                      viewBox="0 0 24 24"
                      fill="none"
                      xmlns="http://www.w3.org/2000/svg"
                      stroke="#ffffff"
                    >
                      <g id="SVGRepo_bgCarrier" stroke-width="0"></g>
                      <g
                        id="SVGRepo_tracerCarrier"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                      ></g>
                      <g id="SVGRepo_iconCarrier">
                        <path
                          d="M20 10V7C20 5.89543 19.1046 5 18 5H6C4.89543 5 4 5.89543 4 7V10M20 10V19C20 20.1046 19.1046 21 18 21H6C4.89543 21 4 20.1046 4 19V10M20 10H4M8 3V7M16 3V7"
                          stroke="#ffffff"
                          stroke-width="2"
                          stroke-linecap="round"
                        ></path>
                        <rect
                          x="6"
                          y="12"
                          width="3"
                          height="3"
                          rx="0.5"
                          fill="#ffffff"
                        ></rect>
                        <rect
                          x="10.5"
                          y="12"
                          width="3"
                          height="3"
                          rx="0.5"
                          fill="#ffffff"
                        ></rect>
                        <rect
                          x="15"
                          y="12"
                          width="3"
                          height="3"
                          rx="0.5"
                          fill="#ffffff"
                        ></rect>
                      </g>
                    </svg>
                  </span>
                </div>
              </div>
            </div>

            <div class="button-group d-flex justify-content-between">
              <button class="btn btn-primary mt-3" @click="register">
                Create Account
              </button>
              <button class="btn btn-primary mt-3" @click="switchPage">
                Go to Login
              </button>
            </div>
          </form>
        </div>
      </div>

      <div class="col-6 d-flex justify-content-end">
        <img src="../assets/Login.png" alt="register" class="img-fluid" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.container-fluid {
  padding-right: 0;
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

input[type="date"] {
  color: #888888;
}

input[type="date"]::-webkit-calendar-picker-indicator {
  opacity: 0;
  position: absolute;
  left: 0;
  width: 100%;
  height: 100%;
  cursor: pointer;
}

.input-icon-wrapper {
  position: relative;
  width: 100%;

  input {
    width: 100%;
    padding-left: 2.5rem;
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
  padding-inline: 2.5rem;
  padding-block: 0.5rem;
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
</style>
