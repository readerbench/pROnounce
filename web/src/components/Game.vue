<template>
  <div>
    <div>
      <div class="row d-flex justify-content-evenly" id="header">
        <div class="col-2 text-center" id="logo">
          <img
            class="pr-logo"
            src="../assets/background/logo-flat-1.png"
            alt="logo image"
          />
          <button
            id="pr-restart"
            class="btn btn-wood fs-2 px-4 py-3 mt-1"
            v-on:click="restartGame"
          >
            Restart game
          </button>
          <div class="mx-4 p-2 pr-container-dark">
            <div class="text-center p-3 pr-container-paper">
              <div v-for="level of levels" :key="level.level">
                <p class="pr-level pr-text-dark cursor-pointer text-center m-0">
                  Level {{ level.level }}
                </p>
                <div>
                  <!-- word list -->
                  <div
                    class="cursor-pointer text-center"
                    v-for="word of level.words"
                    :key="word.id"
                  >
                    <span
                      class="pr-font-big p-0"
                      :class="{
                        'pr-selected' : word.selected,
                        'pr-success': word.score == 3,
                        'pr-warning': word.score == 2,
                        'pr-failure': word.score == 1,
                        'pr-not-started': word.score == 0
                      }"
                      v-on:click="selectWord(word)"
                    >
                      {{ word.wordRo }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-6" id="title">
          <div>
            <img
              class="pr-logo"
              src="../assets/background/wood-header-1.png"
              alt="logo image"
            />
          </div>

          <div class="row pr-container-dark p-2 m-0 mx-4">
            <!-- content -->
            <div v-if="selectedWord.score == 0" class="row pr-container-paper-1 m-0">
              <div class="col-4 text-center mt-3 align-self-center">
                <div>
                  <!-- word -->
                  <h3 class="pr-text-dark pr-title m-0">{{selectedWord.wordRo}}</h3>
                  <!-- phonetic -->
                  <span v-for="(item, index) in selectedWord.phonetic" :key="selectedWord.vueId + index" class="pr-phonetic pr-text-dark m-0"
                    :class="{
                      'pr-success': selectedWord.phoneticScore[index] == 3,
                      'pr-warning': selectedWord.phoneticScore[index] == 2,
                      'pr-failure': selectedWord.phoneticScore[index] == 1,
                      'pr-not-started': selectedWord.phoneticScore[index] == 0
                    }">
                    {{item}}
                    </span>
                </div>
                <div class="mt-3">
                  <!-- word en -->
                  <span class="pr-subtitle">{{ selectedWord.wordEn }} - </span>
                  <!-- definition -->
                  <span class="pr-subtitle">{{ selectedWord.definition }}</span>
                </div>
              </div>
              <div class="col-8 mt-4 mb-2 d-flex align-items-center" style="min-height: 400px">
                <!-- videos -->
                <div :class="{'d-none': isVideoBuffering}">
                  <div
                    id="pr-play-video"
                    class="cursor-pointer"
                    :class="{ 'd-none': !showPlayVideo }"
                    v-on:click="playVideo"
                  >
                    <img
                      :src="require('@/assets/icons/play-solid.svg')"
                      key="play"
                      :style="{
                        width: '10vh',
                        height: '10vh'
                      }"
                    />
                  </div>
                  <video preload="auto" :class="{'d-none': !isFastVideo}" :key="'fast' + selectedWord.vueId"
                    ref="prVideoFast" class="pr-video"
                    :src="require(`@/assets/images/${selectedWord.wordEn.toLowerCase()}/${selectedWord.wordEn.toLowerCase()}-fast.mp4`)"
                    @loadedmetadata="onLoadedVideoMetadata">
                  </video>
                  <video preload="auto" :class="{'d-none': isFastVideo}" :key="'slow' + selectedWord.vueId"
                    ref="prVideoSlow" class="pr-video"
                    :src="require(`@/assets/images/${selectedWord.wordEn.toLowerCase()}/${selectedWord.wordEn.toLowerCase()}-slow.mp4`)"
                    >
                  </video>
                  
                  <!-- slow button -->
                  <div class="d-flex justify-content-center">
                    <button class="align-center btn pr-btn-outline" v-on:click="slowVideo">
                      <img
                        :src="require('@/assets/icons/turtle-solid.svg')"
                        :style="{
                          height: '20px',
                        }"
                        class="mx-auto my-auto"
                      />
                      Play slowly...
                    </button>
                  </div>
                  
                </div>
                <!-- loading gif -->
                <div :class="{'d-none': !isVideoBuffering}" class="lds-roller mx-auto">
                  <div></div><div></div><div></div><div></div><div></div><div></div><div></div><div></div>
                </div>
              </div>
            </div>
            <!-- results -->
            <div v-else class="row pr-container-paper-1 m-0 d-flex justify-content-center">
              <div class="col text-center">
                <div id="stars" class="mt-5 py-3" v-if="selectedWord.score > 0">
                  <img v-for="n in selectedWord.score"
                  :src="require('@/assets/icons/star-solid.svg')"
                  :class="'star-' + n"
                  :key="n"
                  :style="{
                    width: '10vh',
                    height: '10vh'
                  }"
                  />

                  <img v-for="n in (3 - selectedWord.score)"
                  :src="require('@/assets/icons/star-regular.svg')"
                  :key="n"
                  :class="'star-' + (4 - n)"
                  :style="{
                    width: '10vh',
                    height: '10vh'
                  }"
                  />
                </div>
                <h2 id="pr-victory" class="pr-phonetic-large">VICTORY</h2>
                <h3 class="pr-text-dark pr-title m-0">{{selectedWord.wordRo.toLowerCase()}}</h3>
                <!-- phonetic -->
                <div class="">
                  <span v-for="(item, index) in selectedWord.phonetic" :key="selectedWord.vueId + index" class="pr-phonetic-large pr-text-dark m-0 me-3"
                  :class="{
                    'pr-success': selectedWord.phoneticScore[index] == 3,
                    'pr-warning': selectedWord.phoneticScore[index] == 2,
                    'pr-failure': selectedWord.phoneticScore[index] == 1,
                    'pr-not-started': selectedWord.phoneticScore[index] == 0
                  }">
                  {{item}}
                  </span>
                </div>
                <div class="d-flex justify-content-center mb-5 mt-5">
                  <button id="pr-retry" class="p-4 me-3 cursor-pointer pr-btn-control btn-pill"
                    @click="retryLevel">RESTART</button>
                  <button v-if="selectedWord.id !== 15" id="pr-next" class="p-4 pr-btn-control cursor-pointer btn-pill"
                  @click="selectNextWord">NEXT LEVEL</button>
                </div>
              
              </div>
            </div>
          </div>
          <!-- record -->
          <div class="row" v-if="selectedWord.score == 0">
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
        <!-- character -->
        <div class="col-2 position-relative" id="pr-character">
          <img
            class="pr-girl"
            :src="require(`@/assets/character/${selectedWord.score}.png`)"
            alt="logo image"
          />
        </div>
      </div>
    </div>

    <footer class="footer py-3">
      <div class="d-flex justify-content-between mx-5">
        <span class="my-auto" style="font-size: 1.2rem">Big thanks to <i>Mihaela Ursan</i> for the design <span class="text-danger ms-1">&#10084;</span></span>
        <button class="btn btn-light btn-lg btn-wiggle" @click="isFeedbackModalVisible = true;">Give us feedback</button>
      </div>
    </footer>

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
import { v4 as uuidv4 } from 'uuid';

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
              definition: "Used when meeting or greeting someone.",
              phonetic: ["s", "aˈ", "l", "u", "t"],
              phonemes: ["s", "a", "l", "u", "t"],
              phoneticScore: [0, 0, 0, 0, 0],
              selected: true,
              score: 0,
            },
            {
              id: 2,
              wordRo: "Mulțumesc",
              wordEn: "Thanks",
              definition: "Used to tell someone that you are grateful because they have given you something or done something for you.",
              selected: false,
              phonetic: ["m", "u", "l.", "ʦ", "uˈ", "m", "e", "s", "k"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0, 0, 0],
              phonemes: ["m", "u", "l", "tz", "u", "m", "e", "s", "k"],
              score: 0,
            },
            {
              id: 3,
              wordRo: "Amuzant",
              wordEn: "Funny",
              definition: "The ability to be amused by something seen, heard, or thought about, sometimes causing you to smile or laugh.",
              selected: false,
              phonetic: ["a.", "m", "u'", "z", "a", "n", "t"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0],
              phonemes: ["a", "m", "u", "z", "a", "n", "t"],
              score: 0,
            },
            {
              id: 4,
              wordRo: "Carte",
              wordEn: "Book",
              definition: "A written text that can be published in printed or electronic form.",
              selected: false,
              phonetic: ["ˈk", "a", "r.", "t", "e"],
              phoneticScore: [0, 0, 0, 0, 0],
              phonemes: ["k", "a", "r", "t", "e"],
              score: 0,
            },
            {
              id: 5,
              wordRo: "Prieten",
              wordEn: "Friend",
              definition:
                "A person with whom one has a bond of mutual affection.",
              selected: false,
              phonetic: ["p", "r", "i'", "e.", "t", "e", "n"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0],
              phonemes: ["p", "r", "i", "j", "e", "t", "e", "n"],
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
                "A small creature with a soft, wet body and a round shell, that moves very slowly and often eats garden plants.",
              selected: false,
              phonetic: ["m", "e", "l", "k"],
              phoneticScore: [0, 0, 0, 0],
              phonemes: ["m", "e", "l", "k"],
              score: 0,
            },
            {
              id: 7,
              wordRo: "Ploaie",
              wordEn: "Rain",
              definition:
                "The condensed moisture of the atmosphere falling visibly in separate drops.",
              selected: false,
              phonetic: ["ˈp", "l", "o̯", "a.", "j", "e"],
              phoneticScore: [0, 0, 0, 0, 0, 0],
              phonemes: ["p", "l", "o0", "a", "j", "e"],
              score: 0,
            },
            {
              id: 8,
              wordRo: "Izvor",
              wordEn: "Spring",
              definition:
                "A place where water naturally flows out from the ground.",
              selected: false,
              phonetic: ["i", "z'", "v", "o", "r"],
              phoneticScore: [0, 0, 0, 0, 0],
              phonemes: ["i", "z", "v", "o", "r"],
              score: 0,
            },
            {
              id: 9,
              wordRo: "Dorință",
              wordEn: "Wish",
              definition:
                "Feel or express a strong desire or hope for something.",
              selected: false,
              phonetic: ["d", "o'", "r", "i", "n.", "ʦ", "ə"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0],
              phonemes: ["d", "o", "r", "i", "n", "tz", "aa"],
              score: 0,
            },
            {
              id: 10,
              wordRo: "Limpede",
              wordEn: "Clear",
              definition: "Pure or easy to see through, with no marks or areas that are less transparent.",
              selected: false,
              phonetic: ["'l", "i", "m.", "p", "e.", "d", "e"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0],
              phonemes: ["l", "i", "m", "p", "e", "d", "e"],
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
              definition: "A small animal that lives in water, is covered with scales, and breathes by taking water in through its mouth.",
              selected: false,
              phonetic: ["p", "e", "ʃ.", "t", "i'", "ʃ", "o", "r"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0, 0],
              phonemes: ["p", "e", "sh", "t", "i", "sh", "o", "r"],
              score: 0,
            },
            {
              id: 12,
              wordRo: "Prăjitură",
              wordEn: "Cake",
              definition: "An item of soft sweet food made from flour, eggs, fat, and sugar mixed together and baked.",
              selected: false,
              phonetic: ["p", "r", "ə.", "ʒ", "i'", "t", "u.", "r", "ə"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0, 0, 0],
              phonemes: ["p", "r", "aa", "Z", "i", "t", "u", "r", "aa"],
              score: 0,
            },
            {
              id: 13,
              wordRo: "Pârâu",
              wordEn: "Stream",
              definition: "Water that flows naturally along a fixed route formed by a channel cut into rock or ground, usually at ground level.",
              selected: false,
              phonetic: ["p", "ɨˈ", "r", "ɨ", "w"],
              phoneticScore: [0, 0, 0, 0, 0],
              phonemes: ["p", "aa", "r", "ii", "u"],
              score: 0,
            },
            {
              id: 14,
              wordRo: "Mlaștină",
              wordEn: "Swamp",
              definition: "An area of uncultivated ground where water collects.",
              selected: false,
              phoneticScore: [0, 0, 0, 0, 0, 0, 0, 0],
              phonetic: ["'m", "l", "a", "ʃ.", "t", "i.", "n", "ə"],
              phonemes: ["m", "l", "a", "sh", "t", "i", "n", "aa"],
              score: 0,
            },
            {
              id: 15,
              wordRo: "Furtună",
              wordEn: "Storm",
              definition:
                "A violent disturbance of the atmosphere with strong winds and usually rain, thunder, lightning, or snow.",
              selected: false,
              phonetic: ["f", "u", "rˈ", "t", "u", "n", "ə"],
              phoneticScore: [0, 0, 0, 0, 0, 0, 0],
              phonemes: ["f", "u", "r", "t", "u", "n", "aa"],
              score: 0,
            },
          ],
        },
      ],
      selectedWord: {
        id: 1,
        vueId: 100,
        wordRo: "Salut",
        wordEn: "Hello",
        definition: "Used when meeting or greeting someone.",
        selected: true,
        phonetic: ["s", "aˈ", "l", "u", "t"],
        phoneticScore: [0, 0, 0, 0, 0],
        phonemes: ["s", "a", "l", "u", "t"],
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
      showPlayVideo: true,
      isFastVideo: true,
      isVideoBuffering: true,
      uuid: '',
    };
  },
  methods: {
    onLoadedVideoMetadata: function(e) {
      let player = e.target;
      player.width = player.clientWidth;
      player.height = player.clientHeight;

      this.isVideoBuffering = false;
    },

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
      this.selectedWord.vueId = Math.random();

      this.showPlayVideo = true;
      this.isFastVideo = true;
      this.isVideoBuffering = true;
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
              this.selectedWord.vueId = Math.random();

              this.showPlayVideo = true;
              this.isFastVideo = true;
              this.isVideoBuffering = true;

              break;
            }
          }
        }
      }
    },

    retryLevel: function() {
      this.selectedWord.score = 0;
      for (let i= 0; i < this.selectedWord.phoneticScore.length; i ++) {
        this.selectedWord.phoneticScore[i] = 0;
      }
    },

    restartGame: function () {
      for (let level of this.levels) {
        for (let word of level.words) {
          word.selected = false;
          word.score = 0;
          for (let i= 0; i < word.phoneticScore.length; i ++) {
            word.phoneticScore[i] = 0;
          }
        }
        level.score = 0;
      }

      this.levels[0].words[0].selected = true;
      this.selectWord(this.levels[0].words[0]);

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
      // this.recordingFinished = true;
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
      formData.append("phonemes", this.selectedWord.phonemes);
      formData.append("save", this.canSave);
      formData.append("id", this.uuid);

      this.axios
        .post("https://pronounce.readerbench.com/api/decode", formData)
        .then((result) => {
          
          if (this.selectedWord.wordRo === "Prieten") { //TODO: fix in backend
            // i and j should be merged together
            // phonetic: ["p", "r", "i'", "e.", "t", "e", "n"],
            // phonemes: ["p", "r", "i", "j", "e", "t", "e", "n"], // index 2 & 3

            result.data.scores[2] = Math.round( (result.data.scores[2] + result.data.scores[3]) / 2);
            result.data.scores[3] = 0;

            result.data.scores.splice(3, 1);
          }

          this.selectedWord.score = Math.round(result.data.scores.reduce((partial, current) => partial + current, 0) / result.data.scores.length);
          this.selectedWord.phoneticScore = result.data.scores;
          // this.selectNextWord();

          if (this.selectedWord.id == 15) {
            setTimeout(this.showFeedbackWindow, 4000);
          }
          // this.showFeedbackWindow();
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

    closePermissionModal: function (data) {
      this.isPermissionModalVisible = false;
      this.canSave = data;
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

    updateFeedback: function (type, value) {
      console.log(type);
      console.log(value);
      
      let data = {
        id: this.uuid,
        field: type,
        value
      }

      this.axios
        .post("https://pronounce.readerbench.com/api/feedback", data)
        .then((result) => {
          console.log(result);
        })
        .catch((error) => {
          console.log(error);
        });
    },

    playVideo: function (type) {
      let videoPlayer;
      if (type == "slow") {
        videoPlayer = this.$refs.prVideoSlow;
      } else {
        videoPlayer = this.$refs.prVideoFast;
      }

      videoPlayer.play();

      this.showPlayVideo = false;

      videoPlayer.onended = this.onVideoEnded;
    },

    onVideoEnded: function () {
      this.showPlayVideo = true;
      this.isFastVideo = true;
    },

    slowVideo: function () {
      this.isFastVideo = false;
      this.playVideo("slow");
    },    
  },
  created: function () {
    console.log("created");
    this.canSave = false;
    this.showPermissionsModal();

    this.uuid = uuidv4();
  },
  mounted: function () {
    this.idle = new IdleJs({
      idle: 600000, // 10 minutes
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

.star-1 { transform: rotate(-90deg) }
.star-2 { transform: translate(0, -25%); }
.star-3 { transform: rotate(90deg); }

#pr-retry {
  background-color: #1bace3;
  border-color: #178dbb;
}

#pr-retry:hover {
  background-color: #1eb8f5;
}

#pr-next {
  background-color: #21ca20;
  border-color: #1ca31c;
}

#pr-next:hover {
  background-color: #24e424;
}

.pr-btn-control {
  font-size: 3rem;
  color: white;
  border-radius: 15px;
  padding: 1rem;
}

#pr-character {
  left: -200px;
  top: 45vh;
}

#pr-restart {
  border-radius: 10px;
  color: white;
  width: 300px;
}

.pr-container-dark {
  background-color: #04413c;
}

.pr-container-paper {
  background-image: url("../assets/background/bg-paper.png");
  background-size: cover;
  background-repeat: no-repeat;
}

.pr-container-paper-1 {
  background-image: url("../assets/background/bg-paper-2.png");
  background-size: cover;
  background-repeat: no-repeat;
}

a {
  color: #42b983;
}
.pr-font-big {
  font-size: 1.5rem;
  line-height: normal;
}

.pr-level {
  font-family: "PassionOne";
  font-size: 2rem;
}

.pr-text-dark {
  color: #6a2603;
}

.pr-bg-dark {
  background-color: #6a2603;
}

.pr-selected {
  color: white !important;
  text-shadow: 1px 1px 2px #6a2603, 0 0 25px #6a2603;
}

.pr-success {
  color: #09726a;
}

.pr-warning {
  color: #f67c08;
}

.pr-failure {
  color: #f21b00;
}

.pr-not-started {
  color: #6a2603;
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
  font-size: 3rem;
}

.pr-phonetic {
  font-size: 2.5rem;
}

.pr-phonetic-large {
  font-size: 4rem;
}

.pr-subtitle {
  font-size: 1.5rem;
  color: #04413c;
}

#pr-record,
#pr-stop {
  width: 25vh;
  height: 25vh;

  box-shadow: 0 0 0 0 rgba(0, 0, 0, 1);
  transform: scale(1);
  animation: pulse 2s infinite;
}

#pr-play-video {
  display: block;
  left: 55%;
  position: absolute;
  top: 35%;
  z-index: 10;
  color: white;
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

.pr-video {
  max-width: 100%;
  height: auto;
  border: solid 5px #6a2603;
  border-radius: 10px;
}

.pr-btn-outline {
  color: #04413c;
  border-color: #04413c;
}

#pr-victory {
  font-family: "Wow";
  font-weight: bold;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #f21b00;
}

video {
  /* override other styles to make responsive */
  width: 100%    !important;
  height: auto   !important;
}

#stars {
  background-image: url(../assets/background/ribbon.png);
  background-repeat: no-repeat;
  background-size: contain;
  background-position: center;
}

.footer {
  color: white;
  position: absolute;
  bottom: 0;
  width: 100%;
  background-color: transparent;
}

/* spinner */
.lds-roller {
  display: inline-block;
  position: relative;
  width: 80px;
  height: 80px;
}
.lds-roller div {
  animation: lds-roller 1.2s cubic-bezier(0.5, 0, 0.5, 1) infinite;
  transform-origin: 40px 40px;
}
.lds-roller div:after {
  content: " ";
  display: block;
  position: absolute;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #04413c;
  margin: -4px 0 0 -4px;
}
.lds-roller div:nth-child(1) {
  animation-delay: -0.036s;
}
.lds-roller div:nth-child(1):after {
  top: 63px;
  left: 63px;
}
.lds-roller div:nth-child(2) {
  animation-delay: -0.072s;
}
.lds-roller div:nth-child(2):after {
  top: 68px;
  left: 56px;
}
.lds-roller div:nth-child(3) {
  animation-delay: -0.108s;
}
.lds-roller div:nth-child(3):after {
  top: 71px;
  left: 48px;
}
.lds-roller div:nth-child(4) {
  animation-delay: -0.144s;
}
.lds-roller div:nth-child(4):after {
  top: 72px;
  left: 40px;
}
.lds-roller div:nth-child(5) {
  animation-delay: -0.18s;
}
.lds-roller div:nth-child(5):after {
  top: 71px;
  left: 32px;
}
.lds-roller div:nth-child(6) {
  animation-delay: -0.216s;
}
.lds-roller div:nth-child(6):after {
  top: 68px;
  left: 24px;
}
.lds-roller div:nth-child(7) {
  animation-delay: -0.252s;
}
.lds-roller div:nth-child(7):after {
  top: 63px;
  left: 17px;
}
.lds-roller div:nth-child(8) {
  animation-delay: -0.288s;
}
.lds-roller div:nth-child(8):after {
  top: 56px;
  left: 12px;
}
@keyframes lds-roller {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* feedback button */
.btn-wiggle {
  animation: 2s wiggle ease infinite;
}

@keyframes wiggle {
  0% {
    transform: rotate(-1deg);
    box-shadow: 0 2px 2px rgba(0,0,0,.2);
  }
  20% {
    transform: rotate(5deg);
  }
  40% {
    transform: rotate(-5deg);
  }
  60% {
    transform: rotate(5deg);
  }
  90% {
    transform: rotate(-1deg);
  }
  100% {
    transform: rotate(0);
    box-shadow: 0 2px 2px rgba(0,0,0,.2);
  }
}


</style>
