const codeInput = document.getElementById("participant-code");
const checkbox = document.getElementById("agree-checkbox");
const dalej = document.getElementById("dalej-button");
const codeError = document.getElementById("code-error");

//spr czy przegladarka podoła
const browserWarning = document.getElementById("browser-warning");

//jesli przelgadarka nie ma modulu kamery lub nie ma funkcji do jej wlaczenia
if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
  browserWarning.hidden = false;
  codeInput.disabled = true;
  checkbox.disabled = true;
  dalej.disabled = true;
}

let stream = null;

dalej.style.opacity = "0.5";

const urlParams = new URLSearchParams(window.location.search);
const urlCode = urlParams.get("code");

if (urlCode !== null) {
  codeInput.value = urlCode.trim();
  codeInput.readOnly = true;
}

codeInput.addEventListener("input", () => {
  codeError.textContent = "";
});

// Okienko pytające o faktyczną zgodę na dostęp do kamerki
checkbox.addEventListener("change", async function () {
  if (checkbox.checked) {
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: false,
      });

      // Jeśli użytkownik odznaczy checkboxa w trakcie pytania o zgodę — wyłącz kamerę
      if (!checkbox.checked) {
        stream.getTracks().forEach((track) => track.stop());
        stream = null;
        return;
      }

      dalej.disabled = false;
      dalej.style.opacity = "1";
    } catch (error) {
      alert("Nie udało się uzyskać dostępu do kamery.");
      checkbox.checked = false;
    }
  } else {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
      stream = null;
    }

    dalej.disabled = true;
    dalej.style.opacity = "0.5";
  }
});

//zeby kamerka niepotrzebnie w tle nie wisiala
function goToCalibration(participationCode, maxSec) {
  if (stream) {
    stream.getTracks().forEach((track) => track.stop());
  }
  const params = new URLSearchParams({
    code: participationCode,
    maxSec: String(maxSec),
  });
  window.location.href = `/calibration?${params.toString()}`;
}

//walidacja kodu uczestnika po kliknieciu "DALEJ"
dalej.addEventListener("click", async function () {
  codeError.textContent = "";
  const code = codeInput.value.trim();

  if (!code) {
    codeError.textContent = "Wpisz kod uczestnika.";
    return;
  }

  //cheat code 67 <3
  if (code === "67") {
    goToCalibration("67", 1800); // 30m wg 1gr
    return;
  }

  //czy kod istnieje get backend
  const response = await fetch(`/api/v1/participation/${code}/config`);

  if (response.ok) {
    const config = await response.json();
    const maxSec = config?.measurements?.maxSessionDurationSec ?? 1800;

    goToCalibration(code, maxSec);
  } else if (response.status === 410) {
    if (urlCode !== null) {
      window.location.href = "/not-found";
      return;
    }
    codeError.textContent = "Ten kod został już zużyty.";
  } else {
    if (urlCode !== null) {
      window.location.href = "/not-found";
      return;
    }
    codeError.textContent = "Podany kod nie istnieje.";
  }
});
