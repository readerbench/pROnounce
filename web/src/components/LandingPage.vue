<template>
  <div class="">
    <div class="mt-5 d-flex justify-content-center">
      <p class="text-white" id="pr-explore">Explore The Romanian Language</p>
    </div>
    <div class="row">
      <div class="col"></div>
      <div class="col my-5 d-flex justify-content-center" id="roball">
        <svg
          xmlns="http://www.w3.org/2000/svg"
          xmlns:xlink="http://www.w3.org/1999/xlink"
          width="100%"
          height="100%"
          viewBox="0 0 870 440"
          preserveAspectRatio="xMinYMin meet"
        >
          <rect
            id="svgEditorBackground"
            x="0"
            y="0"
            width="870"
            height="440"
            style="fill: none; stroke: none"
          />
          <g
            id="e18_group"
            transform="matrix(1.27978 0.157137 -0.157137 1.27978 145.649 86.4022)"
          >
            <circle
              id="e5_circle"
              cx="248.869000"
              cy="77.640400"
              style="fill: yellow; stroke: black; stroke-width: 3.52px"
              r="158.825000"
            />
            <path
              d="M140.647,-38.383c-27.367,32.021,-39.689,52.405,-48.883,85.794c-5.204,33.389,-0.183,89.016,37.908,134.675c18.14,19.722,26.711,29.835,40.901,31.923c59.082,73.914,31.356,-335.093,-8.978,-268.353Z"
              style="stroke: none; fill: blue; stroke-width: 1px"
              id="e11_area3"
            />
            <path
              d="M272.328241,-35.389737c2.562121,-16.060772,-24.723879,25.469473,-41.898634,65.841634c-8.196783,47.35532,-8.163754,98.991811,34.915218,148.64132c21.132783,21.717189,30.700943,31.830566,74.819406,47.884188c44.117915,7.075217,-3.560291,-293.193303,-39.903971,-289.302565Z"
              style="stroke: none; fill: red; stroke-width: 1px"
              id="e13_area3"
              transform="matrix(-1 0 0 -1 632.875 152.913)"
            />
            <circle
              id="e2_circle"
              cx="248.86898803710938"
              cy="77.64041625840018"
              style="fill: none; stroke: black; stroke-width: 3.52px"
              r="158.825000"
            />
          </g>
          <circle
            id="eye-left"
            cx="101.193000"
            cy="70.515300"
            style="fill: white; stroke: black; stroke-width: 3.9px"
            r="51.160000"
            transform="matrix(1 0 0 1 284.308 117.333)"
          />
          <circle
            id="eye-right"
            cx="241.092000"
            cy="71.643600"
            style="fill: white; stroke: black; stroke-width: 3.9px"
            r="51.160000"
            transform="matrix(1 0 0 1 284.308 117.333)"
          />
          <polygon
            style="stroke: black; fill: none"
            stroke-width="1.128205128"
            id="shadow"
            points="383.952 201.949"
          />
          <path
            d="M1.945909,0.945028h0.498111a4,4,0,0,0,-1.038037,-4.159208l1.034604,2.561758l-0.632715,-1.585539a3.345216,3.345216,0,1,1,-3.274543,-2.037285v0.3v-0.3a4,4,0,0,0,-2.828,1.172l-0.543405,2.828h-0.628595a4,4,0,0,1,1.172,-2.828l-0.543405,2.828h-0.628595a4,4,0,0,0,1.172,2.828l2.850327,-0.165584v1.337584a4,4,0,0,1,-2.850327,-1.172l2.850327,-0.165584v1.337584a4,4,0,0,0,2.805673,-1.172l0.487587,-0.520573h0.157235a4,4,0,0,1,-0.368221,0.320892l0.911804,-1.485699Z"
            style="
              fill: black;
              stroke: none;
              vector-effect: non-scaling-stroke;
              stroke-width: 1px;
              fill-opacity: 0.21;
            "
            id="e26_shape"
            transform="matrix(50.5306 0 0 50.8503 522.803 239.946)"
          />
        </svg>
      </div>
      <div class="col"></div>
    </div>
    <div class="row">
      <div class="col"></div>
      <div class="d-grid col-5">
        <button
          class="btn btn-warning text-white btn-xlarge"
          v-on:click="playGame"
        >
          Begin Journey
        </button>
      </div>
      <div class="col"></div>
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
    }
  }
};
</script>

<style scoped>
.btn-xlarge {
  font-size: 7vh;
  border-radius: 20px;
  /* box-shadow: 1px 1px 25px 10px rgb(255 193 8); */
  transform: scale(1);
  animation: pulse 2s infinite;
}

#pr-explore {
  font-family: "Comforter";
  font-size: 8vh;
}

@keyframes pulse {
  0% {
    transform: scale(0.98);
    box-shadow: 0 0 0 0 rgba(255, 193, 8, 0.7);
  }

  70% {
    transform: scale(1);
    box-shadow: 0 0 0 10px rgb(255, 193, 8, 0.3);
  }

  100% {
    transform: scale(0.98);
    box-shadow: 0 0 0 0 rgb(255, 193, 8, 1);
  }
}
</style>
