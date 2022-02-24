<template>
  <div
    class="h-auto w-auto pr-modal-backdrop bg-dark bg-opacity-75 d-flex justify-content-center align-items-center"
  >
    <div
      class="d-flex flex-column pr-modal overflow-hidden"
      role="dialog"
      aria-labelledby="modalTitle"
      aria-describedby="modalDescription"
    >
      <header class="pr-modal-header d-flex fs-2 mb-3" id="modalTitle">
        <span class="">Thank you for playing pROnounce!</span>
      </header>

      <section class="pr-modal-body" id="modalDescription">
        <div class="mb-0 pr-modal-text">
          <p class="pr-modal-text m-0">Could you give us a short feedback?</p>
          <p class="pr-modal-text">
            We will use it for research purposes to enhance the user experience
            in the game.
          </p>
        </div>
        <hr>
        <div id="pr-questions">
          <div id="pr-about">
            <div class="pr-question">
              <p class="pr-modal-text m-0">Where are you from?</p>
              <country-select
                v-model="feedback.country"
                :country="feedback.country"
                :usei18n="false"
                :countryName:="true"
                @input="onClickCountryName"
              />
            </div>
          </div>
          <hr>
          <div class="pr-question">
            <p class="pr-modal-text m-0">How old are you?</p>
            <div class="d-flex justify-content-between">
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('Under 18')"
              >
                Under 18
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('18 - 24')"
              >
                18 - 24
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('25 - 34')"
              >
                25 - 34
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('35 - 44')"
              >
                35 - 44
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('45 - 54')"
              >
                45 - 54
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('55 - 64')"
              >
                55 - 64
              </button>
              <button
                class="btn pr-btn-success pr-age-btn me-3"
                @click="onClickAge('65 or Above')"
              >
                65 or Above
              </button>
            </div>
          </div>
        </div>
        <hr>
        <div id="pr-overall" class="pr-question">
          <p class="pr-modal-text m-0">How would you rate the overall game experience?</p>
          <star-rating
            @update:rating="onGameExperience"
            :show-rating="false"
            :star-size="45"
            :rounded-corners="true"
            :border-width="4"
            :active-color="'#f6ad08'"
            :border-color="'#03413E'"
          ></star-rating>
        </div>
        <hr>
        <div id="pr-fun" class="pr-question">
          <p class="pr-modal-text m-0">How fun was the game?</p>
          <star-rating
            @update:rating="onGameFun"
            :show-rating="false"
            :star-size="45"
            :rounded-corners="true"
            :border-width="4"
            :active-color="'#f6ad08'"
            :border-color="'#03413E'"
          ></star-rating>
        </div>
        <hr>
        <div id="pr-fairness" class="pr-question">
          <p class="pr-modal-text m-0">Was the scoring fair?</p>
          <star-rating
            @update:rating="onGameFair"
            :show-rating="false"
            :star-size="45"
            :rounded-corners="true"
            :border-width="4"
            :active-color="'#f6ad08'"
            :border-color="'#03413E'"
          ></star-rating>
        </div>
        <hr>
        <div id="pr-play" class="pr-question">
          <p class="pr-modal-text m-0">Would you like to play the full version of the game?</p>
          <star-rating
            @update:rating="onGamePlayMore"
            :show-rating="false"
            :star-size="45"
            :rounded-corners="true"
            :border-width="4"
            :active-color="'#f6ad08'"
            :border-color="'#03413E'"
          ></star-rating>
        </div>
      </section>

      <footer class="pr-modal-footer d-flex flex-column">
        <div class="modal__action d-flex justify-content-center">
          <button
            class="btn btn-lg btn-outline-dark mt-3 me-3"
            @click="onFailure"
          >
            Exit
          </button>
        </div>
      </footer>
    </div>
  </div>
</template>

<script>
import StarRating from "vue-star-rating";

export default {
  name: "FeedbackModal",
  components: {
    StarRating,
  },
  data() {
    return {
      feedback: {
        age: "",
        country: "",
        rateExperience: 0,
        ratePrediction: 0,
        rateFun: 0,
        // rateEaseOfUse: 0,
        ratePlayMore: 0,
      },
    };
  },
  methods: {
    onFailure() {
      this.canSave = false;
      this.closeModal();
    },
    closeModal() {
      this.$emit("close");
    },
    onClickAge: function (age) {
      this.feedback.age = age;
      this.$emit("update", "age", age);
    },
    onClickCountryName: function (event) {
      this.feedback.country = event.target.value;
      this.$emit("update", "country", event.target.value);
    },
    onGameExperience: function (rating) {
      this.feedback.rateExperience = rating;
      this.$emit("update", "rateExperience", rating);
    },
    onGameFun: function (rating) {
      this.feedback.rateFun = rating;
      this.$emit("update", "rateFun", rating);
    },
    onGameFair: function (rating) {
      this.feedback.ratePrediction = rating;
      this.$emit("update", "ratePrediction", rating);
    },
    onGamePlayMore: function (rating) {
      this.feedback.ratePlayMore = rating;
      this.$emit("update", "ratePlay", rating);
    },
  },
};
</script>
