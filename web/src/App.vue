<template>
  <!-- header -->
  <!-- <div> -->
    <!-- <div class="logo header">
      <span class="logo-default ms-3 me-1">p</span>
      <span class="logo-highlight-1">R</span>
      <span class="logo-highlight-2 me-1">O</span>
      <span class="logo-default">nounce</span>
    </div> -->
    <router-view></router-view>
  <!-- </div> -->
</template>

<script>

export default {
  name: "App",
  methods: {
    showFirstPage() {
      this.$router.push("/");
    },
  },
  mounted: function () {
    this.showFirstPage();
  },
};
</script>

<style>
@font-face {
  font-family: "PassionOne";
  src: local("SourceSans3-Bold"),
    url(./assets/fonts/SourceSans3-Bold.ttf) format("truetype");
}

body {
  margin: 0px;
  /* background-image: url("./assets/background/background.jpeg"); */
  background-repeat: no-repeat;
  background-size: cover;
  background-color: #205220;
  background-position-y: 100px;
  overflow: hidden;
}

#app {
  font-family: "PassionOne";
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #03413e;
}

.logo-default {
  font-family: "PassionOne";
  font-size: 50px;
  color: white;
}

.logo-highlight-1 {
  font-family: "PassionOne";
  font-size: 50px;
  color: red;
  font-weight: bold;
}

.logo-highlight-2 {
  font-family: "PassionOne";
  font-size: 50px;
  color: yellow;
  font-weight: bold;
}

.header {
  background-color: #205220;
  border-bottom: 1px solid #9bb4c2;
  padding: 10px;
}

.content {
  margin: 20px;
}

.cursor-pointer {
  cursor: pointer;
}

.pr-modal-backdrop {
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 20;
}

.pr-modal {
  box-shadow: 2px 2px 20px 1px;
  border-radius: 15px;
  top: auto;
  left: auto;
  padding: 20px;
  background-color: #F1C27E;
  border: solid 2px #601802;
  z-index: 30;
}

.pr-btn-success {
  background-color: #03413E;
  color: white;
}
</style>
