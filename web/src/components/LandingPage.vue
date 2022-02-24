<template>
  <div class="">
    <div class="row d-flex justify-content-evenly" id="header">
      <div class="col-2" id="logo">
        <img
          class="pr-logo"
          src="../assets/background/logo-flat-1.png"
          alt="logo image"
        />
      </div>
      <div class="col-6 position-relative" id="title">
        <img
          class="pr-logo"
          src="../assets/background/wood-header-1.png"
          alt="logo image"
        />
        <span class="pr-text-shadow text-white position-absolute" style="font-size: 6vh; top: 50%; left: 10%;">
          Explore the Romanian Language
        </span>
      </div>
    </div>
    <div class="row pr-center">
      <div class="col-3"></div>
      <div class="col-5 align-self-center">
        <button
          class="btn btn-wood text-white btn-xlarge pr-text-shadow"
          v-on:click="playGame"
        >
          Begin Journey
        </button>
      </div>
      <div class="col position-relative" id="pr-character">
        <img
          class="pr-girl"
          src="../assets/character/0.png"
          alt="logo image"
        />
      </div>
      
    </div>
  </div>
</template>

<script>
export default {
  name: "LandingPage",
  props: [],
  methods: {
    playGame: function () {
      this.$router.push("/play");
    },
  },
};
</script>

<style>

.pr-text-shadow {
  text-shadow: 2px 2px 0 #692606,
    -2px 2px 0 #692606,
    2px -2px 0 #692606,
    -2px -2px 0 #692606,
    0px 2px 0 #692606,
    0px -2px 0 #692606,
    -2px 0px 0 #692606,
    2px 0px 0 #692606,
    4px 4px 0 #692606,
    -4px 4px 0 #692606,
    4px -4px 0 #692606,
    -4px -4px 0 #692606,
    0px 4px 0 #692606,
    0px -4px 0 #692606,
    -4px 0px 0 #692606,
    4px 0px 0 #692606,
    2px 4px 0 #692606,
    -2px 4px 0 #692606,
    2px -4px 0 #692606,
    -2px -4px 0 #692606,
    4px 2px 0 #692606,
    -4px 2px 0 #692606,
    4px -2px 0 #692606,
    -4px -2px 0 #692606;
}

.btn-xlarge {
  font-size: 6vh;
  font-family: "PassionOne";
  border-radius: 20px;
  width: 100%;
}

.pr-logo {
  height: 20vh;
}

.pr-girl {
  height: 50vh;
}

#pr-character {
  left: -100px;
}

.pr-center {
  margin-top: 25vh;
}

.btn-wood {
  background-image: url("../assets/background/wood-btn.png");
  background-size: cover;
  background-repeat: no-repeat;
  background-position: center;
  border: solid 2px #601802;
}
</style>
