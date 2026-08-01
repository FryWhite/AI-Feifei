export const PET_FRAMES = Object.freeze({
  idle: Object.freeze([
    'assets/actions/idle/idle_0.png',
    'assets/actions/idle/idle_1.png',
  ]),
  click: Object.freeze([
    'assets/actions/click/click_0.png',
    'assets/actions/click/click_1.png',
    'assets/actions/click/click_2.png',
    'assets/actions/click/click_3.png',
  ]),
  talk: Object.freeze([
    'assets/actions/talk/talk_0.png',
    'assets/actions/talk/talk_1.png',
    'assets/actions/talk/talk_2.png',
    'assets/actions/talk/talk_3.png',
  ]),
});

const FRAME_DELAYS = Object.freeze({ idle: 450, click: 120, talk: 180 });

export class AnimationStateMachine {
  action = 'idle';
  #talking = false;

  click() {
    this.action = 'click';
  }

  startTalking() {
    this.#talking = true;
    this.action = 'talk';
  }

  stopTalking() {
    this.#talking = false;
    this.action = 'idle';
  }

  sequenceCompleted() {
    if (this.action === 'click') {
      this.action = this.#talking ? 'talk' : 'idle';
    }
  }
}

export class PetAnimator {
  #image;
  #machine = new AnimationStateMachine();
  #timer = null;
  #runId = 0;

  constructor(imageElement) {
    this.#image = imageElement;
  }

  async preload() {
    await Promise.all(
      Object.values(PET_FRAMES).flat().map((source) => new Promise((resolve) => {
        const image = new Image();
        image.onload = resolve;
        image.onerror = resolve;
        image.src = source;
      })),
    );
  }

  start() {
    this.#play('idle');
  }

  click() {
    this.#machine.click();
    this.#play('click');
  }

  startTalking() {
    this.#machine.startTalking();
    this.#play('talk');
  }

  stopTalking() {
    this.#machine.stopTalking();
    this.#play('idle');
  }

  #play(action) {
    this.#runId += 1;
    const runId = this.#runId;
    if (this.#timer !== null) clearTimeout(this.#timer);
    const frames = PET_FRAMES[action];
    let frameIndex = 0;

    const showNext = () => {
      if (runId !== this.#runId) return;
      this.#image.src = frames[frameIndex];
      frameIndex += 1;
      if (frameIndex >= frames.length) {
        if (action === 'click') {
          this.#machine.sequenceCompleted();
          this.#play(this.#machine.action);
          return;
        }
        frameIndex = 0;
      }
      this.#timer = setTimeout(showNext, FRAME_DELAYS[action]);
    };
    showNext();
  }
}
