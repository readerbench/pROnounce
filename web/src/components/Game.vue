<template>
  <div class="container content">
    <div class="row">
      <!-- content -->
      <div class="col-3 justify-content-center">
        <!-- level -->
        <button class="btn btn-success fs-2 px-4 py-3" v-on:click="restartGame">
          Restart game
        </button>
        <div v-for="level of levels" :key="level.level">
          <h2
            class="pr-level my-4 cursor-pointer"
            v-on:click="level.selected = !level.selected"
          >
            Level {{ level.level }}
          </h2>
          <div v-if="level.selected">
            <!-- word list -->
            <div
              class="cursor-pointer"
              v-for="word of level.words"
              :key="word.wordRo"
            >
              <span
                class="ms-3 pr-font-big"
                :class="{
                  'pr-success': word.score >= 50,
                  'pr-failure': 0 < word.score < 50,
                  'pr-not-started': word.score == 0,
                  'pr-selected': word.selected,
                }"
                v-on:click="selectWord(word)"
              >
                {{ word.wordRo }}
              </span>
            </div>
          </div>
        </div>
      </div>
      <div class="col">
        <div class="row text-center">
          <div>
            <!-- word -->
            <span class="pr-title me-2">{{ selectedWord.wordRo }}</span>
            <div
              class="d-inline-block mx-4 my-2 bg-white rounded-circle pr-dot"
            ></div>
            <!-- phonetic -->
            <span class="pr-phonetic">{{ selectedWord.phonetic }}</span>
          </div>
          <div>
            <!-- word en -->
            <span class="pr-subtitle">{{ selectedWord.wordEn }} - </span>
            <!-- definition -->
            <span class="pr-subtitle"> {{ selectedWord.definition }}</span>
          </div>
        </div>
        <div class="row mt-4">
          <div class="col">
            <!-- photo -->
            <img
              class="pr-image"
              :src="
                require(`@/assets/images/${selectedWord.wordEn.toLowerCase()}/image.jpg`)
              "
              alt="The image for the current word"
            />
          </div>
          <div class="col">
            <!-- video -->
            <img
              class="pr-image"
              :src="
                require(`@/assets/images/${selectedWord.wordEn.toLowerCase()}/image.jpg`)
              "
              alt="The image for the current word"
            />
          </div>
        </div>
        <div class="row mt-4">
          <!-- record -->
          <div class="row">
            <audio
              id="pr-audio"
              ref="audioDisplay"
              :class="{ 'd-none': !recordingFinished }"
              controls
            ></audio>
            <div
              id="pr-record"
              v-if="!recordingInProgress"
              class="cursor-pointer d-flex my-4 mx-auto border rounded-circle bg-danger border-success"
              v-on:click="startRecord"
            >
              <img
                :src="require('@/assets/icons/microphone-solid.svg')"
                key="record"
                :style="{
                  width: '17vh',
                  height: '17vh',
                }"
                class="mx-auto my-auto"
              />
            </div>
            <div
              id="pr-stop"
              v-if="recordingInProgress"
              class="cursor-pointer d-flex my-4 mx-auto border rounded-circle bg-danger border-danger"
              v-on:click="stopRecord"
            >
              <img
                :src="require('@/assets/icons/stop-solid.svg')"
                key="stop"
                :style="{
                  width: '15vh',
                  height: '15vh',
                }"
                class="mx-auto my-auto"
              />
            </div>
          </div>
        </div>
      </div>
      <div class="col"></div>
    </div>

    <permission-modal
      :class="{
        'd-flex': isPermissionModalVisible,
        'd-none': !isPermissionModalVisible,
      }"
      @close="closePermissionModal"
    ></permission-modal>
    <feedback-modal
      :class="{
        'd-flex': isFeedbackModalVisible,
        'd-none': !isFeedbackModalVisible,
      }"
      @close="closeFeedbackModal"
      @update="updateFeedback"
    ></feedback-modal>
  </div>
</template>

<script>
import IdleJs from "idle-js";
import PermissionModal from "./modals/PermissionModal.vue";
import FeedbackModal from "./modals/FeedbackModal.vue";

export default {
  name: "Game",
  props: [],
  components: { PermissionModal, FeedbackModal },
  data: function () {
    return {
      score: 0,
      levels: [
        {
          level: 1,
          selected: true,
          score: 0,
          words: [
            {
              id: 1,
              wordRo: "Salut",
              wordEn: "Hello",
              definition: "Used as a greeting.",
              phonetic: "saˈlut",
              selected: true,
              score: 0,
            },
            {
              id: 2,
              wordRo: "Mulțumesc",
              wordEn: "Thanks",
              definition: "An expression of gratitude.",
              selected: false,
              phonetic: "mul.ʦuˈmesk",
              score: 0,
            },
            {
              id: 3,
              wordRo: "Amuzant",
              wordEn: "Funny",
              definition: "Causing laughter or amusement.",
              selected: false,
              phonetic: "a.mu'zant",
              score: 0,
            },
            {
              id: 4,
              wordRo: "Carte",
              wordEn: "Book",
              definition: "A written or printed work consisting of pages.",
              selected: false,
              phonetic: "ˈkar.te",
              score: 0,
            },
            {
              id: 5,
              wordRo: "Prieten",
              wordEn: "Friend",
              definition:
                "A person with whom one has a bond of mutual affection.",
              selected: false,
              phonetic: "pri'e.ten",
              score: 0,
            },
          ],
        },
        {
          level: 2,
          selected: false,
          score: 0,
          words: [
            {
              id: 6,
              wordRo: "Melc",
              wordEn: "Snail",
              definition:
                "A mollusc with a single spiral shell into which the whole body can be withdrawn.",
              selected: false,
              phonetic: "melk",
              score: 0,
            },
            {
              id: 7,
              wordRo: "Ploaie",
              wordEn: "Rain",
              definition:
                "The condensed moisture of the atmosphere falling visibly in separate drops.",
              selected: false,
              phonetic: "ˈplo̯a.je",
              score: 0,
            },
            {
              id: 8,
              wordRo: "Izvor",
              wordEn: "Spring",
              definition:
                "Move or jump suddenly or rapidly upwards or forwards.",
              selected: false,
              phonetic: "iz'vor",
              score: 0,
            },
            {
              id: 9,
              wordRo: "Dorință",
              wordEn: "Wish",
              definition:
                "Feel or express a strong desire or hope for something.",
              selected: false,
              phonetic: "do'rin.ʦə",
              score: 0,
            },
            {
              id: 10,
              wordRo: "Limpede",
              wordEn: "Clear",
              definition: "Easy to perceive, understand, or interpret.",
              selected: false,
              phonetic: "'lim.pe.de",
              score: 0,
            },
          ],
        },
        {
          level: 3,
          selected: false,
          score: 0,
          words: [
            {
              id: 11,
              wordRo: "Peștișor",
              wordEn: "Small fish",
              definition: "",
              selected: false,
              phonetic: "peʃ.ti'ʃor",
              score: 0,
            },
            {
              id: 12,
              wordRo: "Prăjitură",
              wordEn: "Cake",
              definition: "An item of soft sweet food.",
              selected: false,
              phonetic: "prə.ʒi'tu.rə",
              score: 0,
            },
            {
              id: 13,
              wordRo: "Pârâu",
              wordEn: "Stream",
              definition: "A small, narrow river.",
              selected: false,
              phonetic: "pɨˈrɨw",
              score: 0,
            },
            {
              id: 14,
              wordRo: "Mlaștină",
              wordEn: "Swamp",
              definition:
                "An area of uncultivated ground where water collects.",
              selected: false,
              phonetic: "'mlaʃ.ti.nə",
              score: 0,
            },
            {
              id: 15,
              wordRo: "Furtună",
              wordEn: "Storm",
              definition:
                "A violent disturbance of the atmosphere with strong winds and usually rain, thunder, lightning, or snow.",
              selected: false,
              phonetic: "furˈtunə",
              score: 0,
            },
          ],
        },
      ],
      selectedWord: {
        id: 1,
        wordRo: "Salut",
        wordEn: "Hello",
        definition: "Used as a greeting.",
        selected: true,
        phonetic: "saˈlut",
        score: 0,
      },
      mediaRecorder: null,
      recordingFinished: false,
      recordingInProgress: false,
      recordingChunks: [],
      idle: null,
      canSave: false,
      isPermissionModalVisible: false,
      isFeedbackModalVisible: false,
    };
  },
  methods: {
    deselectAllWords: function () {
      for (let level of this.levels) {
        for (let word of level.words) {
          word.selected = false;
        }
      }
    },

    selectWord: function (currentWord) {
      // deselect all other words
      this.deselectAllWords();

      currentWord.selected = true;
      // save the current word
      this.selectedWord = currentWord;

      this.showFeedbackWindow();
    },

    selectNextWord: function () {
      this.deselectAllWords();

      const nextId = this.selectedWord.id + 1;
      if (nextId <= 15) {
        // 15 = total number of words
        for (let level of this.levels) {
          for (let word of level.words) {
            if (word.id == nextId) {
              word.selected = true;
              this.selectedWord = word;
              break;
            }
          }
        }
      }

      this.showFeedbackWindow();
    },

    restartGame: function () {
      for (let level of this.levels) {
        for (let word of level.words) {
          word.selected = false;
          word.score = 0;
        }
        level.score = 0;
      }

      this.levels[0].words[0].selected = true;
    },

    startRecord: function () {
      var device = navigator.mediaDevices.getUserMedia({ audio: true });
      device.then((stream) => {
        this.recordingChunks = [];

        this.mediaRecorder = new MediaRecorder(stream);
        this.mediaRecorder.start(1000);

        this.recordingInProgress = true;

        this.mediaRecorder.ondataavailable = this.onRecordAvailable;
        this.mediaRecorder.onstop = this.onStopRecording;
      });
    },

    stopRecord: function () {
      this.mediaRecorder.stop();
      this.recordingFinished = true;
      this.recordingInProgress = false;
    },

    onRecordAvailable: function (e) {
      this.recordingChunks.push(e.data);
    },

    onStopRecording: function () {
      let audio = document.getElementById("pr-audio");

      let blob = new Blob(this.recordingChunks, {
        type: this.mediaRecorder.mimeType,
      });
      this.recordingChunks = [];
      let audioURL = URL.createObjectURL(blob);
      audio.controls = true;
      audio.src = audioURL;

      this.sendRecording(blob);
    },

    sendRecording: function (blob) {
      let formData = new FormData();
      const extension = blob.type.split(/[/;]/)[1];
      formData.append("file", blob, `file.${extension}`);
      formData.append("word", this.selectedWord.wordRo);
      formData.append("save", this.canSave);

      this.axios
        .post("http://141.85.232.72:5000/decode", formData)
        .then((data) => {
          // display score and
          // animate ball

          this.selectedWord.score = 10;
          this.selectNextWord();

          console.log(data);
        })
        .catch((error) => {
          console.log(error);
        });
    },

    onUserIdle: function () {
      console.log("idle " + window.location.href);
      this.$router.push("/");
    },

    onUserActive: function () {
      console.log("active " + window.location.href);
      this.idle.reset();
    },

    closePermissionModal: function () {
      this.isPermissionModalVisible = false;
    },

    showPermissionsModal: function () {
      this.isPermissionModalVisible = true;
    },

    closeFeedbackModal: function () {
      this.isFeedbackModalVisible = false;
    },

    showFeedbackWindow: function () {
      if (this.selectedWord.id == 15) {
        this.isFeedbackModalVisible = true;
      }
    },

    updateFeedback: function(data) {
      console.log(data);
      // TODO: send to server data + unique id (uuid)
    }
  },
  created: function () {
    console.log("created");
    this.canSave = false;
    this.showPermissionsModal();
  },
  mounted: function () {
    this.idle = new IdleJs({
      idle: 60000, // 10 minutes
      onIdle: this.onUserIdle,
      onActive: this.onUserActive,
    });
    this.idle.start();
  },
  beforeUnmount: function () {
    this.idle.stop();
    this.idle = null;
  },
};
</script>

<!-- Add "scoped" attribute to limit CSS to this component only -->
<style scoped>
h3 {
  margin: 40px 0 0;
}
ul {
  list-style-type: none;
  padding: 0;
}
li {
  display: inline-block;
  margin: 0 10px;
}
a {
  color: #42b983;
}
.pr-font-big {
  font-size: 2.2rem;
}

.pr-level {
  font-family: "Roboto";
  font-size: 2.5rem;
  color: white;
}

.pr-selected {
  color: white !important;
  text-shadow: 1px 1px 2px #ffab00, 0 0 25px #fbff00;
}

.pr-success {
  color: green;
}

.pr-failure {
  color: red;
}

.pr-not-started {
  color: #d2cfec;
}

.pr-image {
  max-width: 100%;
  height: auto;
  border-radius: 1rem;
  border: 1px solid rgb(221, 221, 221);
  padding: 5px;
  background-color: white;
}

.pr-title {
  font-size: 5vh;
  color: white;
}

.pr-phonetic {
  font-size: 4vh;
  color: white;
}

.pr-subtitle {
  font-size: 2vh;
  color: white;
}

#pr-record,
#pr-stop {
  width: 25vh;
  height: 25vh;

  box-shadow: 0 0 0 0 rgba(0, 0, 0, 1);
  transform: scale(1);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    transform: scale(0.95);
    box-shadow: 0 0 0 0 rgba(0, 0, 0, 0.7);
  }

  70% {
    transform: scale(1);
    box-shadow: 0 0 0 10px rgba(0, 0, 0, 0);
  }

  100% {
    transform: scale(0.95);
    box-shadow: 0 0 0 0 rgba(0, 0, 0, 0);
  }
}

.pr-dot {
  width: 10px;
  height: 10px;
}
</style>
