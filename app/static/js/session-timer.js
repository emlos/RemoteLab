const timerEl = document.getElementById("timer");
const stopModal = document.getElementById("stop-modal");
const code = localStorage.getItem("participationCode");
const maxSec = Number(localStorage.getItem("maxSessionDurationSec")) || 1800;
const startedAt =
  Number(localStorage.getItem("sessionStartedAt")) || Date.now();
localStorage.setItem("sessionStartedAt", String(startedAt));

let ended = false;

function endSession() {
  if (ended) return;
  ended = true;
  clearInterval(timer);

  if (code && code !== "67") {
    fetch(`/api/v1/participation/${code}/complete`, {
      method: "POST",
      keepalive: true,
    });
  }

  localStorage.removeItem("participationCode");
  localStorage.removeItem("maxSessionDurationSec");
  localStorage.removeItem("sessionStartedAt");

  stopModal?.classList.add("hidden");
  document.getElementById("session-ended-screen")?.classList.remove("hidden");
}

function tick() {
  const left = Math.max(
    0,
    maxSec - Math.floor((Date.now() - startedAt) / 1000),
  );
  const min = String(Math.floor(left / 60)).padStart(2, "0");
  const sec = String(left % 60).padStart(2, "0");
  timerEl.textContent = ` ${min}:${sec}`;
  if (left === 0) endSession();
}

// okienko po kliknieciu STOP
document.getElementById("stop-button").addEventListener("click", () => {
  stopModal.classList.remove("hidden");
});

// zamkniecie okienka - powrot do badania
document.getElementById("cancel-stop-btn").addEventListener("click", () => {
  stopModal.classList.add("hidden");
});

// potwierdzenie konca badania
document
  .getElementById("confirm-stop-btn")
  .addEventListener("click", endSession);

// zamkniecie sesji
window.addEventListener("pagehide", endSession);

tick();
const timer = setInterval(tick, 1000);
