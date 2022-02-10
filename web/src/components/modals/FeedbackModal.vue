<template>
  <div
    class="h-auto w-auto pr-modal-backdrop bg-dark bg-opacity-10 d-flex justify-content-center align-items-center"
  >
    <div
      class="bg-light d-flex flex-column pr-modal overflow-hidden"
      role="dialog"
      aria-labelledby="modalTitle"
      aria-describedby="modalDescription"
    >
      <header class="pr-modal-header d-flex" id="modalTitle">
        <span class="">Thank you for playing pROnounce!</span>
      </header>

      <section class="pr-modal-body" id="modalDescription">
        <div class="mt-5">
          <p>Could you give us a short feedback?</p>
          <p>
            We will use it for research purposes to enhance the user experience
            in the game.
          </p>
        </div>
        <div id="pr-questions">
          <div id="pr-about">
            <p>Tell us about yourself</p>
            <div class="pr-question">
              <p>Where are you from?</p>
              <country-select
                v-model="feedback.country"
                :country="feedback.country"
                :usei18n="false"
                :countryName:="true"
              />
            </div>
          </div>
          <div class="pr-question">
            <p>How old are you?</p>
            <div class="d-flex justify-content-between">
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('Under 18')"
              >
                Under 18
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('18 - 24')"
              >
                18 - 24
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('25 - 34')"
              >
                25 - 34
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('35 - 44')"
              >
                35 - 44
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('45 - 54')"
              >
                45 - 54
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('55 - 64')"
              >
                55 - 64
              </button>
              <button
                class="btn btn-primary pr-age-btn me-3"
                @click="onClickAge('65 or Above')"
              >
                65 or Above
              </button>
            </div>
          </div>
        </div>
        <div id="pr-overall" class="pr-question">
          <p>How would you rate the overall game experience?</p>
          <star-rating
            @update:rating="onGameExperience"
            :star-size="50"
            :rounded-corners="true"
            :border-width="4"
          ></star-rating>
        </div>
        <div id="pr-fun" class="pr-question">
          <p>How fun was the game?</p>
          <star-rating
            @update:rating="onGameFun"
            :star-size="50"
            :rounded-corners="true"
            :border-width="4"
          ></star-rating>
        </div>
        <div id="pr-fairness" class="pr-question">
          <p>Was the scoring fair?</p>
          <star-rating
            @update:rating="onGameFair"
            :star-size="50"
            :rounded-corners="true"
            :border-width="4"
          ></star-rating>
        </div>
        <div id="pr-play" class="pr-question">
          <p>Would you like to play the full version of the game?</p>
          <star-rating
            @update:rating="onGamePlayMore"
            :star-size="50"
            :rounded-corners="true"
            :border-width="4"
          ></star-rating>
        </div>
      </section>

      <footer class="pr-modal-footer d-flex flex-column">
        <div class="modal__action d-flex justify-content-center">
          <button
            class="btn btn-lg btn-outline-dark mt-3 me-3"
            @update:rating="onFailure"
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
        rateEaseOfUse: 0,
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
      this.$emit("update", this.feedback);
    },
    onGameExperience: function (rating) {
      this.feedback.rateExperience = rating;
      this.$emit("update", this.feedback);
    },
    onGameFun: function (rating) {
      this.feedback.rateFun = rating;
      this.$emit("update", this.feedback);
    },
    onGameFair: function (rating) {
      this.feedback.ratePrediction = rating;
      this.$emit("update", this.feedback);
    },
    onGamePlayMore: function (rating) {
      this.feedback.ratePlayMore = rating;
      this.$emit("update", this.feedback);
    },
  },
};
</script>

<style>
.pr-modal-backdrop {
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  right: 0;
}

.pr-modal {
  box-shadow: 2px 2px 20px 1px;
  border-radius: 15px;
  top: auto;
  left: auto;
  padding: 20px;
}
</style>
