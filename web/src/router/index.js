import { createRouter, createWebHashHistory } from "vue-router";

import Game from "../components/Game.vue";
import LandingPage from "../components/LandingPage";

const routes = [
  { path: "/", component: LandingPage },
  { path: "/play", component: Game },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;