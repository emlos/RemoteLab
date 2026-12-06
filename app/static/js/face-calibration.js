(function () {
  // ID, INSTRUKCJA, CZAS W SEKUNDACH
  const STEPS = [
    ["neutral", "rozluźznij twarz i popatrz na ekran", 4],
    ["brow-up", "unieś brwi do góry", 2.5],
    ["brow-down", "zmarszcz brwi w dół", 2.5],
    ["smile", "szczerzymy ząbki", 2.5],
    ["sad", "smutna mina", 2.5],
    ["kiss", "usta w dziubek", 2.5],
    ["mouth-open", "otwórz usta", 2.5],
    ["eye-blink-left", "zamknij lewe oko", 2.5],
    ["eye-blink-right", "zamknij prawe oko", 2.5],
    ["eye-wide", "otwórz szeroko oczy", 2.5],
    ["cheek-puff", "nadmuchaj policzki", 2.5],
    ["tongue-out", "wyciągnij jezyk tygrysie", 2.5],
  ];
  const PREP_MS = 2000; // odliczenie przed zadaniem
  const LM_EVERY = 3; // zapisuj 478 punktów twarzy co 3 klatki

  let active = false,
    facePresent = false,
    onDone = null,
    timer = null;
  let step = 0,
    phase = "prep",
    phaseMs = 0,
    lastTick = 0;
  let frameNo = 0,
    names = null;
  const frames = [],
    stepStats = [];

  const gazeDot = document.getElementById("gaze-dot");
  const points = document.querySelectorAll(".point");
  const camera = document.getElementById("camera");
  const eyeCanvas = document.getElementById("eye-canvas");

  const box = document.getElementById("face-calibration");
  const els = {
    title: box.querySelector(".fo-title"),
    text: box.querySelector(".fo-text"),
    count: box.querySelector(".fo-count"),
    bar: box.querySelector(".fo-bar"),
    state: box.querySelector(".fo-state"),
  };

  // Zbieranie danych z kamery wołane ze skryptu eyetracking.js
  window.onFaceFrame = function (result, now, hasFace) {
    facePresent = hasFace;
    if (!active || !hasFace) return;
    // Rejestruje dane tylko kiedy użytkownik robi minę
    if (phase !== "hold") return;

    const kategorie = result.faceBlendshapes?.[0]?.categories;
    if (!kategorie) return;
    if (!names) names = kategorie.map((c) => c.categoryName);

    const rec = {
      t: Math.round(now),
      step: STEPS[step][0],
      bs: kategorie.map((c) => +c.score.toFixed(4)), // 52 blendshape'y
      head: Array.from(
        result.facialTransformationMatrixes?.[0]?.data || [],
      ), // macierz głowy 4x4
    };
    if (frameNo++ % LM_EVERY === 0 && result.faceLandmarks?.[0]) {
      // 478 punktów (x,y,z)
      rec.lm = result.faceLandmarks[0].flatMap((p) => [
        +p.x.toFixed(4),
        +p.y.toFixed(4),
        +p.z.toFixed(4),
      ]);
    }
    frames.push(rec);
  };

  // Odmierza czas i przechodzi do kolejnego kroku
  function tick_tok() {
    const now = performance.now();
    phaseMs += now - lastTick;
    lastTick = now;

    if (phase === "prep" && phaseMs >= PREP_MS) {
      phase = "hold";
      phaseMs = 0;
    } else if (phase === "hold" && phaseMs >= STEPS[step][2] * 1000) {
      nextStep();
    }

    if (active) render();
  }

  // Przechodzi do kolejnego kroku kalibracji
  function nextStep() {
    const id = STEPS[step][0];
    stepStats.push({
      step: id,
      frames: frames.filter((f) => f.step === id).length,
    });
    step++;
    phase = "prep";
    phaseMs = 0;
    if (step >= STEPS.length) finish();
  }

  // Odświeża interfejs na ekranie
  function render() {
    if (step >= STEPS.length) return;
    els.title.textContent =
      "Kalibracja twarzy: " + (step + 1) + "/" + STEPS.length;
    els.text.textContent = STEPS[step][1];
    els.count.textContent =
      phase === "prep"
        ? Math.max(1, Math.ceil((PREP_MS - phaseMs) / 1000))
        : "trzymaj minę";
    els.bar.style.width =
      phase === "hold"
        ? Math.min(100, (phaseMs / (STEPS[step][2] * 1000)) * 100) + "%"
        : "0%";
  }

  // Profil osoby: wartości neutralne oraz zakres min-max
  function Profile() {
    const neutral = frames.filter((f) => f.step === "neutral");
    const pct = (arr, p) =>
      arr.slice().sort((a, b) => a - b)[
        Math.min(arr.length - 1, Math.floor(p * arr.length))
      ];
    const profile = {};
    if (!names || !neutral.length) return profile;
    names.forEach((n, i) => {
      const all = frames.map((f) => f.bs[i]);
      const nowa = neutral.map((f) => f.bs[i]);
      profile[n] = {
        neutral: pct(nowa, 0.5),
        min: pct(all, 0.02),
        max: pct(all, 0.98),
      };
    });
    return profile;
  }

  function finish() {
    active = false;
    clearInterval(timer);

    els.text.textContent = "Kalibracja twarzy zakończona";
    els.count.textContent = "✓";
    els.bar.style.width = "100%";
    const data = {
      createdAt: new Date().toISOString(),
      blendshapeNames: names,
      steps: STEPS.map((s) => s[0]),
      step_stats: stepStats,
      profile: Profile(),
      frames,
    };
    try {
      const { frames: _frames, ...profileData } = data;
      localStorage.setItem(
        "faceCalibrationProfile",
        JSON.stringify(profileData),
      );
    } catch (error) {
      console.error(
        "Nie udało się zapisać profilu kalibracji twarzy.",
        error,
      );
      els.text.textContent =
        "Nie udało się zapisać profilu kalibracji twarzy";
      return;
    }
    setTimeout(() => onDone && onDone(), 800);
  }

  // Startuje kalibrację twarzy i ustawia callback po zakończeniu
  window.startFaceCalibration = function (cb) {
    onDone = cb;
    active = true;
    step = 0;
    phase = "prep";
    phaseMs = 0;
    frames.length = 0;
    stepStats.length = 0;
    frameNo = 0;
    names = null;
    facePresent = false;
    lastTick = performance.now();

    gazeDot.style.display = "none";
    points.forEach((p) => (p.style.display = "none"));
    camera.style.opacity = "0.75"; // podgląd twarzy podczas zadań
    eyeCanvas.style.opacity = "1";
    box.style.display = "flex";
    timer = setInterval(tick_tok, 100);
  };
})();