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
        <span class="">Welcome to pROnounce!</span>
      </header>

      <section class="pr-modal-body" id="modalDescription">
        <div class="">
          <p class="mb-0 pr-modal-text">Can we save your recordings from the game?</p>
          <p class="pr-modal-text">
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
          <button class="btn btn-lg pr-btn-success mt-3" @click="onSuccess">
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
      this.$emit("close", this.canSave);
    },
  },
};
</script>

