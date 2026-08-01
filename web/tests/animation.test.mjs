import test from 'node:test';
import assert from 'node:assert/strict';

import {
  AnimationStateMachine,
  PET_FRAMES,
} from '../js/animation.js';

test('animation frames are complete and numerically ordered', () => {
  assert.deepEqual(PET_FRAMES.idle, [
    'assets/actions/idle/idle_0.png',
    'assets/actions/idle/idle_1.png',
  ]);
  assert.equal(PET_FRAMES.click.length, 4);
  assert.equal(PET_FRAMES.talk.length, 4);
});

test('click animation returns to idle when it completes', () => {
  const machine = new AnimationStateMachine();
  machine.click();
  assert.equal(machine.action, 'click');
  machine.sequenceCompleted();
  assert.equal(machine.action, 'idle');
});

test('click during talking resumes talking when it completes', () => {
  const machine = new AnimationStateMachine();
  machine.startTalking();
  machine.click();
  machine.sequenceCompleted();
  assert.equal(machine.action, 'talk');
  machine.stopTalking();
  assert.equal(machine.action, 'idle');
});
