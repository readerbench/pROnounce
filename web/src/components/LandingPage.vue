<template>
  <div class="">
    <div class="row d-flex justify-content-evenly" id="header">
      <div class="col-2" id="logo">
        <img
          class="pr-logo"
          src="../assets/background/logo-flat.png"
          alt="logo image"
        />
      </div>
      <div class="col-6" id="title">
        <img
          class="pr-logo"
          src="../assets/background/title-flat.png"
          alt="logo image"
        />
      </div>
    </div>
    <div class="row pr-center">
      <div class="col-3"></div>
      <div class="col-5 align-self-center">
        <button
          class="btn btn-wood text-white btn-xlarge"
          v-on:click="playGame"
        >
          Begin Journey
        </button>
      </div>
      <div class="col position-relative" id="pr-character">
        <img
          class="pr-girl"
          src="../assets/character/idle.png"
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

.btn-xlarge {
  font-size: 7vh;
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
