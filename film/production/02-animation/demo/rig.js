const ROOT = new URL("../../01-character/layers/", import.meta.url);

const FRONT_FILES = [
  "head", "torso",
  "arm-upper-l", "arm-lower-l", "hand-l",
  "arm-upper-r", "arm-lower-r", "hand-r",
  "thigh-l", "shin-l", "foot-l",
  "thigh-r", "shin-r", "foot-r"
];
const SIDE_FILES = [
  "head", "torso", "arm-upper", "arm-lower", "hand",
  "thigh-far", "shin-far", "foot-far",
  "thigh-near", "shin-near", "foot-near"
];

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error(url));
    image.src = url;
  });
}

async function loadSet(folder, files) {
  const images = {};
  await Promise.all(files.map(async (name) => {
    images[name] = await loadImage(new URL(`${folder}/${name}.png?v=20`, ROOT).href);
  }));
  const joints = await fetch(new URL(`${folder}/joints.json?v=19`, ROOT)).then((r) => r.json());
  const sprite = await loadImage(new URL(`${folder}/sprite.png?v=6`, ROOT).href);
  return { images, joints, sprite };
}

export async function loadRig() {
  const [front, side, three, back] = await Promise.all([
    loadSet("front", FRONT_FILES),
    loadSet("side", SIDE_FILES),
    loadImage(new URL("three-quarter/sprite.png", ROOT).href),
    loadImage(new URL("back/sprite.png", ROOT).href)
  ]);
  return { front, side, three, back };
}

function hinge(ctx, pivot, angle) {
  ctx.translate(pivot[0], pivot[1]);
  ctx.rotate(angle);
  ctx.translate(-pivot[0], -pivot[1]);
}

function limb(ctx, image, pivot, angle) {
  hinge(ctx, pivot, angle);
  ctx.drawImage(image, 0, 0);
}

function armChain(ctx, upper, forearm, hand, shoulder, elbow, wrist, upperAngle, elbowAngle, handAngle) {
  hinge(ctx, shoulder, upperAngle);
  ctx.drawImage(upper, 0, 0);
  hinge(ctx, elbow, elbowAngle);
  ctx.save();
  hinge(ctx, wrist, handAngle || 0);
  ctx.drawImage(hand, 0, 0);
  ctx.restore();
  ctx.drawImage(forearm, 0, 0);
}

export function drawFront(ctx, rig, x, ground, scale, pose) {
  const { images, joints } = rig.front;
  const h = images.torso.height;
  ctx.save();
  ctx.translate(x, ground - (h - 36) * scale + (pose.bob || 0));
  ctx.scale(scale, scale);
  ctx.rotate(pose.lean || 0);

  const leg = (side, thigh, knee, foot) => {
    ctx.save();
    limb(ctx, images[`thigh-${side}`], joints[`hip-${side}`], thigh);
    limb(ctx, images[`shin-${side}`], joints[`knee-${side}`], knee);
    limb(ctx, images[`foot-${side}`], joints[`ankle-${side}`], foot);
    ctx.restore();
  };
  leg("l", pose.thighL || 0, pose.kneeL || 0, pose.footL || 0);
  leg("r", pose.thighR || 0, pose.kneeR || 0, pose.footR || 0);

  const hipX = (joints["hip-l"][0] + joints["hip-r"][0]) / 2;
  ctx.save();
  limb(ctx, images.torso, [hipX, joints["hip-l"][1]], pose.torso || 0);
  ctx.restore();

  const drawArm = (side, upper, elbow, wrist) => {
    ctx.save();
    armChain(
      ctx,
      images[`arm-upper-${side}`],
      images[`arm-lower-${side}`],
      images[`hand-${side}`],
      joints[`shoulder-${side}`],
      joints[`elbow-${side}`],
      joints[`wrist-${side}`],
      upper,
      elbow,
      wrist
    );
    ctx.restore();
  };
  drawArm("l", pose.armL || 0, pose.elbowL || 0, pose.handL || 0);
  drawArm("r", pose.armR || 0, pose.elbowR || 0, pose.handR || 0);

  ctx.save();
  limb(ctx, images.head, joints.head, pose.head || 0);
  ctx.restore();
  ctx.restore();
}

export function drawSide(ctx, rig, x, ground, scale, pose) {
  const { images, joints } = rig.side;
  const h = images.torso.height;
  ctx.save();
  ctx.translate(x, ground - (h - 28) * scale + (pose.bob || 0));
  ctx.scale(scale * (pose.face || 1), scale);
  if ((pose.face || 1) < 0) ctx.translate(-images.torso.width, 0);
  ctx.rotate(pose.lean || 0);

  const leg = (which, thigh, knee, foot) => {
    ctx.save();
    limb(ctx, images[`thigh-${which}`], joints[`hip-${which}`], thigh);
    limb(ctx, images[`shin-${which}`], joints[`knee-${which}`], knee);
    limb(ctx, images[`foot-${which}`], joints[`ankle-${which}`], foot);
    ctx.restore();
  };
  leg("far", pose.thighFar || 0, pose.kneeFar || 0, pose.footFar || 0);
  leg("near", pose.thighNear || 0, pose.kneeNear || 0, pose.footNear || 0);

  ctx.drawImage(images.torso, 0, 0);
  ctx.save();
  armChain(
    ctx,
    images["arm-upper"],
    images["arm-lower"],
    images.hand,
    joints.shoulder,
    joints.elbow,
    joints.wrist,
    pose.arm || 0,
    pose.elbow || 0,
    pose.hand || 0
  );
  ctx.restore();
  ctx.save();
  limb(ctx, images.head, joints.head, pose.head || 0);
  ctx.restore();
  ctx.restore();
}

export function drawSprite(ctx, image, x, ground, scale, alpha, bob) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, ground - (image.height - 36) * scale + (bob || 0));
  ctx.scale(scale, scale);
  ctx.drawImage(image, 0, 0);
  ctx.restore();
}

export function frontIdle(t) {
  const breath = Math.sin(t * 1.6);
  return {
    bob: breath * -3,
    torso: breath * 0.012,
    head: Math.sin(t * 0.7) * 0.04,
    elbowL: 0.18,
    elbowR: 0.18
  };
}

export function frontWalk(phase, t) {
  const s = Math.sin(phase * Math.PI * 2);
  const liftL = Math.max(0, -s);
  const liftR = Math.max(0, s);
  return {
    thighL: s * 0.28,
    thighR: -s * 0.28,
    kneeL: -liftL * 0.85,
    kneeR: -liftR * 0.85,
    footL: liftL * 0.45,
    footR: liftR * 0.45,
    armL: -s * 0.22,
    armR: s * 0.22,
    elbowL: 0.25 + liftR * 0.25,
    elbowR: 0.25 + liftL * 0.25,
    head: s * 0.03,
    torso: -s * 0.04,
    bob: -Math.pow(Math.cos(phase * Math.PI * 2), 2) * 10,
    lean: 0.02
  };
}

export function sideWalk(phase) {
  const s = Math.sin(phase * Math.PI * 2);
  const passNear = Math.max(0, -s);
  const passFar = Math.max(0, s);
  return {
    thighNear: -s * 0.4,
    thighFar: s * 0.4,
    kneeNear: -passNear * 0.55,
    kneeFar: -passFar * 0.55,
    footNear: passNear * 0.25,
    footFar: passFar * 0.25,
    arm: s * 0.42,
    elbow: 0,
    head: -s * 0.04,
    bob: -Math.pow(Math.cos(phase * Math.PI * 2), 2) * 12,
    lean: 0.06
  };
}

export function carryPose(open) {
  return {
    arm: -0.55,
    elbow: 1.05,
    hand: 0.2,
    thighNear: -0.15,
    thighFar: 0.2,
    kneeNear: 0.15,
    kneeFar: 0.25,
    lean: 0.08,
    bob: -4
  };
}

export function reachPose(bend) {
  return {
    arm: -0.28 * bend,
    elbow: 0.25 + bend * 0.85,
    lean: -0.16 * bend,
    bob: 16 * bend,
    thighNear: 0.15 * bend,
    kneeNear: 0.2 * bend
  };
}
