const codeInput = document.getElementById("participant-code");
const checkbox = document.getElementById("agree-checkbox");
const dalej = document.getElementById("dalej-button");
const codeError = document.getElementById("code-error");

let stream = null;

dalej.style.opacity = "0.5";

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
function goToCalibration() {
  if (stream) {
    stream.getTracks().forEach((track) => track.stop());
    stream = null;
  }
  window.location.href = "/calibration";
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
    localStorage.setItem("participationCode", "67");
    localStorage.setItem("maxSessionDurationSec", "1800"); //30m wg 1gr
    goToCalibration();
    return;
  }
  //czy kod istnieje get backend
  const response = await fetch(`/api/v1/participation/${code}/config`);

  if (response.ok) {
    const config = await response.json();
    const maxSec = config?.measurements?.maxSessionDurationSec ?? 1800;

    localStorage.setItem("participationCode", code);
    localStorage.setItem("maxSessionDurationSec", String(maxSec));
    goToCalibration();
  } else if (response.status === 410) {
    codeError.textContent = "Ten kod został już zużyty.";
  } else {
    codeError.textContent = "Podany kod nie istnieje.";
  }
});
