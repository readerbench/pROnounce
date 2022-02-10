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
        <span class="">Welcome to pROnounce!</span>
      </header>

      <section class="pr-modal-body" id="modalDescription">
        <div class="">
          <p>Can we save your recordings from the game?</p>
          <p>
            We will use it for research purposes to enhance the user experience
            in the game.
          </p>
        </div>
      </section>

      <footer class="pr-modal-footer d-flex flex-column">
        <div class="modal__action d-flex justify-content-between">
          <button
            class="btn btn-lg btn-outline-dark mt-3 me-3"
            @click="onFailure"
          >
            No, sorry...
          </button>
          <button class="btn btn-lg btn-success mt-3" @click="onSuccess">
            Yes, for sure!
          </button>
        </div>
      </footer>
    </div>
  </div>
</template>

<script>
export default {
  name: "PermissionModal",
  // props: ["isModalVisible"],
  data() {
    return {
      canSave: false,
    };
  },
  methods: {
    onSuccess() {
      this.canSave = true;
      this.closeModal();
    },
    onFailure() {
      this.canSave = false;
      this.closeModal();
    },
    closeModal() {
      this.$emit("close");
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
