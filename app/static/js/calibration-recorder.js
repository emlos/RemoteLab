(function () {
  const SAMPLE_INTERVAL_MS = 1000 / 15;
  const MAX_NO_FACE_MS = 5000;

  const EXPRESSION_RULES = {
    neutral: (s) =>
      (s.mouthSmileLeft ?? 0) < 0.25 &&
      (s.mouthSmileRight ?? 0) < 0.25 &&
      (s.browInnerUp ?? 0) < 0.3 &&
      (s.jawOpen ?? 0) < 0.2,
    "brow-up": (s) =>
      (s.browInnerUp ?? 0) > 0.35 ||
      ((s.browOuterUpLeft ?? 0) + (s.browOuterUpRight ?? 0)) / 2 > 0.35,
    "brow-down": (s) =>
      ((s.browDownLeft ?? 0) + (s.browDownRight ?? 0)) / 2 > 0.35,
    smile: (s) =>
      ((s.mouthSmileLeft ?? 0) + (s.mouthSmileRight ?? 0)) / 2 > 0.35,
    sad: (s) =>
      ((s.mouthFrownLeft ?? 0) + (s.mouthFrownRight ?? 0)) / 2 > 0.25 ||
      (s.browInnerUp ?? 0) > 0.3,
    kiss: (s) => (s.mouthPucker ?? 0) > 0.4,
    "mouth-open": (s) => (s.jawOpen ?? 0) > 0.35,
    "eye-blink-left": (s) =>
      (s.eyeBlinkLeft ?? 0) > 0.45 && (s.eyeBlinkRight ?? 0) < 0.35,
    "eye-blink-right": (s) =>
      (s.eyeBlinkRight ?? 0) > 0.45 && (s.eyeBlinkLeft ?? 0) < 0.35,
    "eye-wide": (s) =>
      ((s.eyeWideLeft ?? 0) + (s.eyeWideRight ?? 0)) / 2 > 0.35,
    "cheek-puff": (s) => (s.cheekPuff ?? 0) > 0.35,
    "tongue-out": (s) => (s.tongueOut ?? 0) > 0.35,
  };

  const urlParams = new URLSearchParams(window.location.search);
  const participantCode = urlParams.get("code")?.trim() || null;

  const state = {
    studyId: null,
    participantCode,
    running: false,
    startedAt: 0,
    lastFaceSeenAt: 0,
    timerId: null,
    phase: "eye_calibration", // "eye_calibration" | "expression_calibration"
    expressionPrompt: null,
    expressionStage: "prep", // "prep" | "hold"
    latestFrame: {
      hasFace: false,
      result: null,
      eyeFeatures: null,
      gazePrediction: null,
    },
    samples: [],
  };

  // Pobiera studyId z konfiguracji badania przypisanej do kodu uczestnika
  async function loadStudyConfig() {
    if (!participantCode) return;
    if (participantCode === "67") {
      state.studyId = "dev-67";
      return;
    }

    try {
      const response = await fetch(
        `/api/v1/participation/${encodeURIComponent(participantCode)}/config`,
      );
      if (response.ok) {
        const config = await response.json();
        state.studyId = config.studyId ?? config.study_id ?? config.id ?? null;
      }
    } catch (error) {
      console.error("Nie udało się pobrać studyId z configu:", error);
    }
  }

  loadStudyConfig();

  function extractRawData(result, hasFace) {
    if (!hasFace || !result) {
      return {
        landmarks: null,
        blendshapes: null,
        headMatrix: null,
      };
    }

    const rawLandmarks = result.faceLandmarks?.[0];
    const rawBlendshapes = result.faceBlendshapes?.[0]?.categories;
    const rawMatrix = result.facialTransformationMatrixes?.[0]?.data;

    return {
      landmarks: rawLandmarks
        ? rawLandmarks.map((p) => ({
            x: +p.x.toFixed(5),
            y: +p.y.toFixed(5),
            z: +p.z.toFixed(5),
          }))
        : null,
      blendshapes: rawBlendshapes
        ? rawBlendshapes.map((c) => ({
            categoryName: c.categoryName,
            score: +c.score.toFixed(5),
          }))
        : null,
      headMatrix: rawMatrix
        ? Array.from(rawMatrix, (v) => +Number(v).toFixed(5))
        : null,
    };
  }

  function evaluateExpression(prompt, result, hasFace) {
    if (!hasFace || !prompt || state.expressionStage !== "hold") {
      return false;
    }

    const categories = result?.faceBlendshapes?.[0]?.categories;
    if (!categories?.length) return false;

    const scores = Object.create(null);
    for (const c of categories) {
      scores[c.categoryName] = c.score;
    }

    const rule = EXPRESSION_RULES[prompt];
    return rule ? Boolean(rule(scores)) : true;
  }

  function recordTick() {
    if (!state.running) return;

    const now = performance.now();
    const { hasFace, result, eyeFeatures, gazePrediction } = state.latestFrame;

    if (hasFace) {
      state.lastFaceSeenAt = now;
    } else if (now - state.lastFaceSeenAt > MAX_NO_FACE_MS) {
      // Twarz niewidoczna przez > 5s: nie dodajemy nowych próbek
      return;
    }

    const tMs = Math.round(now - state.startedAt);
    const raw = extractRawData(result, hasFace);

    if (state.phase === "eye_calibration") {
      const target = window.activeCalibrationTarget
        ? {
            xPct: window.activeCalibrationTarget.screenX,
            yPct: window.activeCalibrationTarget.screenY,
          }
        : null;

      const validEyes = Boolean(hasFace && eyeFeatures);

      state.samples.push({
        tMs,
        phase: "eye_calibration",
        target,
        raw,
        derived: {
          eyeFeatures: validEyes
            ? {
                x: +eyeFeatures.x.toFixed(5),
                y: +eyeFeatures.y.toFixed(5),
              }
            : null,
          gaze:
            validEyes && gazePrediction
              ? {
                  xPct: +gazePrediction.xPct.toFixed(2),
                  yPct: +gazePrediction.yPct.toFixed(2),
                }
              : null,
          valid: validEyes,
        },
      });
    } else {
      const validExpression = evaluateExpression(
        state.expressionPrompt,
        result,
        hasFace,
      );

      state.samples.push({
        tMs,
        phase: "expression_calibration",
        prompt: state.expressionPrompt,
        raw,
        derived: {
          valid: validExpression,
        },
      });
    }
  }

  window.calibrationRecorder = {
    start() {
      this.stop();
      const now = performance.now();
      state.running = true;
      state.startedAt = now;
      state.lastFaceSeenAt = now;
      state.phase = "eye_calibration";
      state.expressionPrompt = null;
      state.expressionStage = "prep";
      state.samples = [];
      state.timerId = setInterval(recordTick, SAMPLE_INTERVAL_MS);
    },

    setPhase(phase) {
      state.phase = phase;
    },

    setExpressionState(prompt, stage) {
      state.expressionPrompt = prompt;
      state.expressionStage = stage;
    },

    updateFrame(result, hasFace, eyeFeatures, gazePrediction) {
      state.latestFrame = {
        hasFace,
        result,
        eyeFeatures: hasFace ? eyeFeatures : null,
        gazePrediction: hasFace && eyeFeatures ? gazePrediction : null,
      };
    },

    getPayload() {
      return {
        schemaVersion: 1,
        studyId: state.studyId,
        participantCode: state.participantCode,
        samples: state.samples,
      };
    },

    stop() {
      state.running = false;
      if (state.timerId) {
        clearInterval(state.timerId);
        state.timerId = null;
      }
      const payload = this.getPayload();
      window.calibrationData = payload;
      try {
        sessionStorage.setItem("calibrationData", JSON.stringify(payload));
      } catch (e) {
        console.warn(
          "Nie udało się zapisać danych kalibracji w sessionStorage:",
          e,
        );
      }
      return payload;
    },
  };
})();
