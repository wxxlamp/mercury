// All times are seconds on the 1× edit timeline. Camera keys are [t, x, y, zoom].
function validPose(pose) {
  return Array.isArray(pose) && pose.length === 3 && pose.every(Number.isFinite) && pose[2] > 0;
}

export function holdCamera(from, until, pose) {
  if (!Number.isFinite(from) || !Number.isFinite(until) || until <= from || !validPose(pose)) {
    throw new Error('holdCamera needs an increasing time interval and [x, y, positive zoom]');
  }
  return [[from, ...pose], [until, ...pose]];
}

function tangent(before, current, after) {
  const dtIn = current[0] - before[0], dtOut = after[0] - current[0];
  const dxIn = (current[1] - before[1]) / dtIn, dxOut = (after[1] - current[1]) / dtOut;
  const dyIn = (current[2] - before[2]) / dtIn, dyOut = (after[2] - current[2]) / dtOut;
  const dzIn = (current[3] - before[3]) / dtIn, dzOut = (after[3] - current[3]) / dtOut;
  const inSpeed = Math.hypot(dxIn, dyIn);
  const outSpeed = Math.hypot(dxOut, dyOut);
  // Bisect travel directions, slowing into a reversal. A stationary side gives zero pan.
  let vx = 0, vy = 0;
  if (inSpeed && outSpeed) {
    const halfSpeed = 1 / (1 / inSpeed + 1 / outSpeed);
    vx = halfSpeed * (dxIn / inSpeed + dxOut / outSpeed);
    vy = halfSpeed * (dyIn / inSpeed + dyOut / outSpeed);
  }
  // Work in log zoom so equal ratios feel alike. Keep holds and zoom reversals level.
  const vz = dzIn * dzOut > 0 ? 2 / (1 / dzIn + 1 / dzOut) : 0;
  return [vx, vy, vz];
}

// Compile once per shot. Each interior pose has one velocity shared by both segments.
// A repeated pose holds; the first and last poses ease into and out of rest.
export function createCameraPath(keys) {
  if (!Array.isArray(keys) || !keys.length) throw new Error('A camera path needs at least one key');
  const points = keys.map((key, i) => {
    if (!Array.isArray(key) || !Number.isFinite(key[0]) || !validPose(key.slice(1)) ||
        (i > 0 && key[0] <= keys[i - 1][0])) {
      throw new Error('Invalid or unordered camera key ' + i);
    }
    return [key[0], key[1], key[2], Math.log(key[3])];
  });
  const slopes = points.map((p, i) => i === 0 || i === points.length - 1
    ? [0, 0, 0] : tangent(points[i - 1], p, points[i + 1]));
  const poses = keys.map(key => key.slice(1));

  return function cameraPoseAt(t) {
    if (!Number.isFinite(t)) throw new Error('Camera time must be finite');
    if (t <= points[0][0]) return poses[0].slice();
    const i = points.findIndex(point => t <= point[0]);
    if (i < 0) return poses.at(-1).slice();
    if (t === points[i][0]) return poses[i].slice();
    const a = points[i - 1], b = points[i];
    const duration = b[0] - a[0], u = (t - a[0]) / duration;
    const v = 1 - u;
    const blend = u * u * (3 - 2 * u);
    const lead = duration * u * v * v, trail = -duration * u * u * v;
    const pose = slopes[i].map((endSlope, axis) => a[axis + 1] + (b[axis + 1] - a[axis + 1]) * blend
      + slopes[i - 1][axis] * lead + endSlope * trail);
    // Copy equal zoom values exactly, including throughout an explicit reading hold.
    pose[2] = a[3] === b[3] ? poses[i][2] : Math.exp(pose[2]);
    return pose;
  };
}

function screenPoseAt(track, t) {
  const {x, y, scale, angle = 0} = track(t);
  if (![x, y, scale, angle].every(Number.isFinite) || scale <= 0) {
    throw new Error('Invalid handoff pose at ' + t);
  }
  return {x, y, scale, angle};
}

// from(t) and to(t) describe the shared object in screen coordinates for the whole
// overlap: {x, y, scale, angle}. Use positive scale and unwrapped radians.
// drawBackground(ctx, t, progress) draws just the surroundings. drawSubject(ctx, t)
// draws one copy at its local origin. The returned draw function also returns its pose.
export function createHandoff({start, end, from, to, drawBackground, drawSubject}) {
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start ||
      ![from, to, drawBackground, drawSubject].every(fn => typeof fn === 'function')) {
    throw new Error('A handoff needs an increasing interval, two pose functions and two painters');
  }
  return function drawHandoff(ctx, t) {
    if (!Number.isFinite(t)) throw new Error('Handoff time must be finite');
    const u = Math.max(0, Math.min(1, (t - start) / (end - start)));
    const progress = u * u * u * (10 + u * (-15 + 6 * u));
    let pose;
    if (u === 0) pose = screenPoseAt(from, t);
    else if (u === 1) pose = screenPoseAt(to, t);
    else {
      const a = screenPoseAt(from, t), b = screenPoseAt(to, t);
      pose = {
        x: a.x + (b.x - a.x) * progress,
        y: a.y + (b.y - a.y) * progress,
        scale: Math.exp(Math.log(a.scale) + (Math.log(b.scale) - Math.log(a.scale)) * progress),
        angle: a.angle + (b.angle - a.angle) * progress,
      };
    }
    ctx.save();
    try {
      drawBackground(ctx, t, progress);
    } finally {
      ctx.restore();
    }
    ctx.save();
    try {
      ctx.translate(pose.x, pose.y);
      ctx.rotate(pose.angle);
      ctx.scale(pose.scale, pose.scale);
      drawSubject(ctx, t);
    } finally {
      ctx.restore();
    }
    return pose;
  };
}
