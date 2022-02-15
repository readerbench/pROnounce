import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap";

import { createApp } from "vue";
import App from "./App.vue";

import axios from "axios";
import VueAxios from "vue-axios";
import vueCountryRegionSelect from 'vue3-country-region-select'
import {createI18n} from "vue-i18n"

import router from "./router";

const app = createApp(App);
const i18n = createI18n();

app.use(VueAxios, axios);
app.use(router);
app.use(i18n);
app.use(vueCountryRegionSelect);

app.mount("#app");
