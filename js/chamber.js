/* RELENT chamber
   A single WebGL room behind every exhibition page.
   The globe, the floor, and the dust are the installation.
   Text stays in the HTML so it can be read and selected. */
(function () {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const coarse = window.matchMedia("(pointer: coarse)").matches;
  const narrow = window.matchMedia("(max-width: 860px)").matches;
  if (reduce) return;

  const canvas = document.createElement("canvas");
  canvas.id = "chamber";
  canvas.setAttribute("aria-hidden", "true");
  const skip = document.querySelector(".skip");
  if (skip) skip.after(canvas);
  else document.body.prepend(canvas);

  const gl = canvas.getContext("webgl", {
    alpha: true,
    antialias: false,
    depth: false,
    stencil: false,
    powerPreference: "high-performance"
  });
  if (!gl) {
    canvas.remove();
    return;
  }
  document.documentElement.classList.add("has-chamber");

  const vsSource = [
    "attribute vec3 aPos;",
    "uniform mat4 uMvp;",
    "uniform float uSize;",
    "void main() {",
    "  gl_Position = uMvp * vec4(aPos, 1.0);",
    "  gl_PointSize = uSize;",
    "}"
  ].join("\n");
  const fsSource = [
    "precision mediump float;",
    "uniform vec4 uColor;",
    "void main() {",
    "  gl_FragColor = uColor;",
    "}"
  ].join("\n");

  function shader(type, source) {
    const item = gl.createShader(type);
    gl.shaderSource(item, source);
    gl.compileShader(item);
    return item;
  }
  const program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, vsSource));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, fsSource));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    canvas.remove();
    document.documentElement.classList.remove("has-chamber");
    return;
  }
  gl.useProgram(program);
  const locPos = gl.getAttribLocation(program, "aPos");
  const locMvp = gl.getUniformLocation(program, "uMvp");
  const locColor = gl.getUniformLocation(program, "uColor");
  const locSize = gl.getUniformLocation(program, "uSize");

  function globe(latN, lonN, radius) {
    const data = [];
    for (let i = 1; i < latN; i += 1) {
      const phi = (Math.PI * i) / latN;
      const y = Math.cos(phi) * radius;
      const ring = Math.sin(phi) * radius;
      for (let j = 0; j < lonN; j += 1) {
        const a0 = (j / lonN) * Math.PI * 2;
        const a1 = ((j + 1) / lonN) * Math.PI * 2;
        data.push(Math.cos(a0) * ring, y, Math.sin(a0) * ring, Math.cos(a1) * ring, y, Math.sin(a1) * ring);
      }
    }
    for (let j = 0; j < lonN; j += 1) {
      const a = (j / lonN) * Math.PI * 2;
      const cx = Math.cos(a);
      const sz = Math.sin(a);
      for (let i = 0; i < latN; i += 1) {
        const p0 = (Math.PI * i) / latN;
        const p1 = (Math.PI * (i + 1)) / latN;
        data.push(Math.sin(p0) * cx * radius, Math.cos(p0) * radius, Math.sin(p0) * sz * radius);
        data.push(Math.sin(p1) * cx * radius, Math.cos(p1) * radius, Math.sin(p1) * sz * radius);
      }
    }
    return new Float32Array(data);
  }

  function orbit(radius, segments) {
    const data = [];
    for (let i = 0; i < segments; i += 1) {
      const a0 = (i / segments) * Math.PI * 2;
      const a1 = ((i + 1) / segments) * Math.PI * 2;
      data.push(Math.cos(a0) * radius, 0, Math.sin(a0) * radius, Math.cos(a1) * radius, 0, Math.sin(a1) * radius);
    }
    return new Float32Array(data);
  }

  function barbs(radius, count) {
    const data = [];
    for (let i = 0; i < count; i += 1) {
      const a = (i / count) * Math.PI * 2;
      const reach = i % 3 === 0 ? 1.16 : 1.07;
      data.push(
        Math.cos(a) * radius, 0, Math.sin(a) * radius,
        Math.cos(a) * radius * reach, 0, Math.sin(a) * radius * reach
      );
    }
    return new Float32Array(data);
  }

  function grid(step) {
    const data = [];
    const y = -1.45;
    const half = 7;
    const far = -16;
    for (let x = -half; x <= half; x += step) {
      data.push(x, y, 2, x, y, far);
    }
    for (let z = 2; z >= far; z -= step) {
      data.push(-half, y, z, half, y, z);
    }
    return new Float32Array(data);
  }

  function star() {
    const data = [];
    for (let i = 0; i < 8; i += 1) {
      const a = (i / 8) * Math.PI * 2 - Math.PI / 2;
      const len = i % 2 ? 0.16 : 0.38;
      data.push(0, 0, 0, Math.cos(a) * len, Math.sin(a) * len, 0);
    }
    return new Float32Array(data);
  }

  function dust(count) {
    const data = new Float32Array(count * 3);
    for (let i = 0; i < count; i += 1) {
      data[i * 3] = (Math.random() - 0.5) * 16;
      data[i * 3 + 1] = (Math.random() - 0.35) * 8;
      data[i * 3 + 2] = -Math.random() * 16;
    }
    return data;
  }

  const lat = narrow ? 8 : 14;
  const lon = narrow ? 12 : 22;
  const meshes = {
    grid: mesh(grid(narrow ? 1.4 : 0.85)),
    dust: mesh(dust(narrow ? 48 : 140)),
    globe: mesh(globe(lat, lon, 1.55)),
    ring: mesh(orbit(2.05, narrow ? 48 : 80)),
    barbs: mesh(barbs(2.05, narrow ? 24 : 42)),
    star: mesh(star())
  };

  function mesh(array) {
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, array, gl.STATIC_DRAW);
    return { buffer: buffer, count: array.length / 3 };
  }

  function multiply(a, b) {
    const out = new Float32Array(16);
    for (let col = 0; col < 4; col += 1) {
      for (let row = 0; row < 4; row += 1) {
        out[col * 4 + row] =
          a[row] * b[col * 4] +
          a[4 + row] * b[col * 4 + 1] +
          a[8 + row] * b[col * 4 + 2] +
          a[12 + row] * b[col * 4 + 3];
      }
    }
    return out;
  }

  function perspective(fov, aspect, near, far) {
    const f = 1 / Math.tan(fov / 2);
    const range = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * range, -1,
      0, 0, 2 * far * near * range, 0
    ]);
  }

  function lookAt(eye, center) {
    let zx = eye[0] - center[0];
    let zy = eye[1] - center[1];
    let zz = eye[2] - center[2];
    let len = Math.hypot(zx, zy, zz) || 1;
    zx /= len; zy /= len; zz /= len;
    const up = [0, 1, 0];
    let xx = up[1] * zz - up[2] * zy;
    let xy = up[2] * zx - up[0] * zz;
    let xz = up[0] * zy - up[1] * zx;
    len = Math.hypot(xx, xy, xz) || 1;
    xx /= len; xy /= len; xz /= len;
    const yx = zy * xz - zz * xy;
    const yy = zz * xx - zx * xz;
    const yz = zx * xy - zy * xx;
    return new Float32Array([
      xx, yx, zx, 0,
      xy, yy, zy, 0,
      xz, yz, zz, 0,
      -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
      -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
      -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
      1
    ]);
  }

  function rotX(angle) {
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    return new Float32Array([
      1, 0, 0, 0,
      0, c, s, 0,
      0, -s, c, 0,
      0, 0, 0, 1
    ]);
  }

  function rotY(angle) {
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    return new Float32Array([
      c, 0, -s, 0,
      0, 1, 0, 0,
      s, 0, c, 0,
      0, 0, 0, 1
    ]);
  }

  function translate(x, y, z) {
    return new Float32Array([
      1, 0, 0, 0,
      0, 1, 0, 0,
      0, 0, 1, 0,
      x, y, z, 1
    ]);
  }

  const identity = new Float32Array([
    1, 0, 0, 0,
    0, 1, 0, 0,
    0, 0, 1, 0,
    0, 0, 0, 1
  ]);

  const mark = document.querySelector(".mark-bg");
  const chapter = mark ? Number.parseInt(mark.textContent, 10) || 0 : 0;
  let width = 0;
  let height = 0;
  let proj = identity;
  let mouseX = 0;
  let mouseY = 0;
  let aimX = 0;
  let aimY = 0;
  let drag = 0;
  let dragging = false;
  let lastX = 0;
  let passage = 0;
  let running = true;
  const started = performance.now();
  const dpr = Math.min(window.devicePixelRatio || 1, narrow ? 1.25 : 1.6);

  function resize() {
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.max(1, Math.floor(width * dpr));
    canvas.height = Math.max(1, Math.floor(height * dpr));
    canvas.style.width = width + "px";
    canvas.style.height = height + "px";
    gl.viewport(0, 0, canvas.width, canvas.height);
    proj = perspective(0.82, width / Math.max(height, 1), 0.1, 40);
  }

  function draw(item, model, color, size) {
    gl.bindBuffer(gl.ARRAY_BUFFER, item.buffer);
    gl.enableVertexAttribArray(locPos);
    gl.vertexAttribPointer(locPos, 3, gl.FLOAT, false, 0, 0);
    gl.uniformMatrix4fv(locMvp, false, multiply(proj, multiply(view, model)));
    gl.uniform4fv(locColor, color);
    gl.uniform1f(locSize, size);
    const mode = size > 0 ? gl.POINTS : gl.LINES;
    gl.drawArrays(mode, 0, item.count);
  }

  let view = identity;
  window.addEventListener("pointermove", (event) => {
    aimX = (event.clientX / Math.max(width, 1)) * 2 - 1;
    aimY = (event.clientY / Math.max(height, 1)) * 2 - 1;
    if (!dragging) return;
    drag += (event.clientX - lastX) * 0.005;
    lastX = event.clientX;
  }, { passive: true });

  if (!coarse) {
    window.addEventListener("pointerdown", (event) => {
      if (event.target.closest("a, button, input, textarea, select, nav, .mast, .rail")) return;
      dragging = true;
      lastX = event.clientX;
    });
    window.addEventListener("pointerup", () => { dragging = false; });
    window.addEventListener("pointercancel", () => { dragging = false; });
  }

  function frame(now) {
    if (!running) return;
    const time = (now - started) / 1000;
    mouseX += (aimX - mouseX) * 0.06;
    mouseY += (aimY - mouseY) * 0.06;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const target = window.scrollY / maxScroll;
    passage += (target - passage) * 0.08;
    const eye = [
      mouseX * 0.55,
      0.42 - mouseY * 0.28 - passage * 0.55,
      5.35 - passage * 1.6 + chapter * 0.15
    ];
    view = lookAt(eye, [mouseX * 0.15, -0.15 - passage * 0.2, -2.4]);
    const spin = time * 0.18 + drag + mouseX * 0.35 + chapter * 0.4;
    const globeModel = multiply(
      translate(narrow ? 1.7 : (chapter === 0 ? 2.05 : 3.55), narrow ? 1.55 : 0.22 + passage * 0.45, narrow ? -2.8 : (chapter === 0 ? -1.7 : -2.3) - passage * 0.6),
      multiply(rotY(spin), rotX(0.35))
    );
    const ringModel = multiply(globeModel, rotX(1.15));
    const starModel = translate(narrow ? 1.15 : 2.55, 1.55 + passage * 0.2, -0.4);
    const dustModel = rotY(time * 0.04);

    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    draw(meshes.grid, identity, [0.91, 0.87, 0.77, narrow ? 0.07 : 0.11], 0);
    draw(meshes.dust, dustModel, [0.91, 0.86, 0.75, 0.45], narrow ? 1.4 : 1.8);
    draw(meshes.globe, globeModel, [0.91, 0.87, 0.77, narrow ? 0.2 : 0.42], 0);
    draw(meshes.ring, ringModel, [0.56, 0.16, 0.16, 0.55], 0);
    draw(meshes.barbs, ringModel, [0.62, 0.2, 0.18, narrow ? 0.28 : 0.4], 0);
    draw(meshes.star, starModel, [0.96, 0.95, 0.92, 0.75], 0);
    requestAnimationFrame(frame);
  }

  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE);
  resize();
  window.addEventListener("resize", resize);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      running = false;
      return;
    }
    if (!running) {
      running = true;
      requestAnimationFrame(frame);
    }
  });
  requestAnimationFrame(frame);
})();
