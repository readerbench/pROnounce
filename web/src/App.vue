<template>
  <!-- header -->
  <div>
    <div class="logo header">
      <span class="logo-default ms-3 me-1">p</span>
      <span class="logo-highlight-1">R</span>
      <span class="logo-highlight-2 me-1">O</span>
      <span class="logo-default">nounce</span>
    </div>
    <router-view></router-view>
  </div>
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
  font-family: "Comforter";
  src: local("Comforter"),
    url(./assets/fonts/Comforter-Regular.ttf) format("truetype");
}

@font-face {
  font-family: "Roboto";
  src: local("Roboto"),
    url(./assets/fonts/Roboto-Regular.ttf) format("truetype");
}

body {
  margin: 0px;
  /* background-image: url(./assets/background/background.jpeg); */
  background-repeat: no-repeat;
  background-size: cover;
  background-color: #205220;
  background-position-y: 100px;
}

#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

.logo-default {
  font-family: "Comforter";
  font-size: 50px;
  color: white;
}

.logo-highlight-1 {
  font-family: "Comforter";
  font-size: 50px;
  color: red;
  font-weight: bold;
}

.logo-highlight-2 {
  font-family: "Comforter";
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
</style>
