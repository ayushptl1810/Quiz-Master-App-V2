<script>
import { ref, watch } from "vue";
import LoginPage from "../components/loginPage.vue";
import RegisterPage from "../components/registerPage.vue";

export default {
  name: "login_signup",
  components: {
    LoginPage,
    RegisterPage,
  },

  setup() {
    const show_login = ref(true);
    const transition_name = ref("slide-left");

    watch(show_login, (newVal, oldVal) => {
      if (oldVal === true && newVal === false) {
        transition_name.value = "slide-right";
      } else if (oldVal === false && newVal === true) {
        transition_name.value = "slide-left";
      }
    });

    function toggle_login_register() {
      show_login.value = !show_login.value;
    }

    return {
      show_login,
      transition_name,
      toggle_login_register,
    };
  },
};
</script>

<template>
  <transition :name="transition_name">
    <LoginPage
      v-if="show_login"
      :switch_page="toggle_login_register"
      key="login"
    />
    <RegisterPage v-else :switch_page="toggle_login_register" key="register" />
  </transition>
</template>

<style scoped>
body {
  overflow: hidden;
}

.slide-left-enter-from {
  transform: translateX(100%);
}

.slide-left-enter-to,
.slide-left-leave-from {
  transform: translateX(0%);
}

.slide-left-leave-to {
  transform: translateX(-100%);
}

.slide-right-enter-active,
.slide-right-leave-active {
  transition: transform 1.5s ease;
  position: absolute;
  width: 100%;
}

.slide-right-enter-from {
  transform: translateX(-100%);
}
.slide-right-enter-to,
.slide-right-leave-from {
  transform: translateX(0%);
}
.slide-right-leave-to {
  transform: translateX(100%);
}

.slide-left-enter-active,
.slide-left-leave-active,
.slide-right-enter-active,
.slide-right-leave-active {
  transition: transform 0.5s ease;
  position: absolute;
  width: 100%;
  top: 0;
  left: 0;
  z-index: 1;
}

.slide-left-enter-to,
.slide-right-enter-to {
  z-index: 2;
}
</style>
