import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap";

import { createApp } from "vue";
import App from "./App.vue";

import axios from "axios";
import VueAxios from "vue-axios";

import router from "./router";

// import Game from "./components/Game.vue";


const app = createApp(App);

app.use(VueAxios, axios);
app.use(router);

app.mount("#app");
