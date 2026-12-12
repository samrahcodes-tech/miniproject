const focusLengthInput = document.querySelector("#focus-length");
const breakLengthInput = document.querySelector("#break-length");
const minutesDisplay = document.querySelector("#timer-minutes");
const secondsDisplay = document.querySelector("#timer-seconds");
const timerDisplay = document.querySelector(".timer-display");
const ringProgress = document.querySelector("#timer-ring-progress");
const modeLabel = document.querySelector("#mode-label");
const modeDot = document.querySelector("#mode-dot");
const timerStatus = document.querySelector("#timer-status");
const startButton = document.querySelector("#timer-start");
const pauseButton = document.querySelector("#timer-pause");
const resetButton = document.querySelector("#timer-reset");
const sessionCountDisplay = document.querySelector("#session-count");
const focusTaskInput = document.querySelector("#focus-task");
const focusTaskPreview = document.querySelector("#focus-task-preview");

const SESSION_STORAGE_KEY = "classwise-focus-sessions-v1";
const ringCircumference = 2 * Math.PI * 96;
let mode = "focus";
let remainingSeconds = Number(focusLengthInput.value) * 60;
let totalSeconds = remainingSeconds;
let intervalId = null;
let completedSessions = loadCompletedSessions();

function loadCompletedSessions() {
  try {
    const saved = Number(localStorage.getItem(SESSION_STORAGE_KEY) || 0);
    return Number.isSafeInteger(saved) && saved >= 0 ? saved : 0;
  } catch (error) {
    console.error("Could not read the saved focus session count.", error);
    return 0;
  }
}

function saveCompletedSessions() {
  try {
    localStorage.setItem(SESSION_STORAGE_KEY, String(completedSessions));
  } catch (error) {
    console.error("Could not save the focus session count in this browser.", error);
  }
  sessionCountDisplay.textContent = String(completedSessions);
}

function currentDuration() {
  return Number(mode === "break" ? breakLengthInput.value : focusLengthInput.value) * 60;
}

function renderTimer() {
  const minutes = Math.floor(remainingSeconds / 60);
  const seconds = remainingSeconds % 60;
  minutesDisplay.textContent = String(minutes).padStart(2, "0");
  secondsDisplay.textContent = String(seconds).padStart(2, "0");
  timerDisplay.setAttribute(
    "aria-label",
    `${minutes} minutes ${String(seconds).padStart(2, "0")} seconds remaining`,
  );
  const progress = totalSeconds > 0 ? (totalSeconds - remainingSeconds) / totalSeconds : 0;
  ringProgress.style.strokeDashoffset = String(ringCircumference * progress);
}

function setMode(nextMode) {
  mode = nextMode;
  const isBreak = mode === "break";
  modeLabel.textContent = isBreak ? "BREAK TIME" : "FOCUS TIME";
  modeDot.classList.toggle("break-mode", isBreak);
  timerDisplay.classList.toggle("break-mode", isBreak);
  totalSeconds = currentDuration();
  remainingSeconds = totalSeconds;
  startButton.textContent = isBreak ? "Start break" : "Start focus";
  renderTimer();
}

function completeTimer() {
  clearInterval(intervalId);
  intervalId = null;
  pauseButton.disabled = true;
  if (mode === "focus") {
    completedSessions += 1;
    saveCompletedSessions();
    timerStatus.textContent = "Focus session complete—nice work!";
    startButton.textContent = "Start a short break";
    mode = "focus-complete";
  } else {
    timerStatus.textContent = "Break complete. Ready when you are.";
    startButton.textContent = "Start another focus";
    mode = "break-complete";
  }
}

function startTimer() {
  if (intervalId !== null) return;
  if (mode === "focus-complete") setMode("break");
  else if (mode === "break-complete") setMode("focus");
  if (remainingSeconds <= 0) setMode(mode === "break" ? "break" : "focus");
  timerStatus.textContent = mode === "break" ? "Take a moment for yourself" : "You’re doing great—one step at a time";
  startButton.disabled = true;
  pauseButton.disabled = false;
  intervalId = window.setInterval(() => {
    remainingSeconds = Math.max(remainingSeconds - 1, 0);
    renderTimer();
    if (remainingSeconds === 0) completeTimer();
  }, 1000);
}

function pauseTimer() {
  if (intervalId === null) return;
  clearInterval(intervalId);
  intervalId = null;
  timerStatus.textContent = "Paused. Resume whenever you’re ready.";
  startButton.disabled = false;
  startButton.textContent = "Resume";
  pauseButton.disabled = true;
}

function resetTimer() {
  clearInterval(intervalId);
  intervalId = null;
  mode = "focus";
  totalSeconds = currentDuration();
  remainingSeconds = totalSeconds;
  modeLabel.textContent = "FOCUS TIME";
  modeDot.classList.remove("break-mode");
  timerDisplay.classList.remove("break-mode");
  timerStatus.textContent = "Ready when you are";
  startButton.textContent = "Start focus";
  startButton.disabled = false;
  pauseButton.disabled = true;
  renderTimer();
}

function updateDuration() {
  const focusLength = Number(focusLengthInput.value);
  const breakLength = Number(breakLengthInput.value);
  if (!Number.isInteger(focusLength) || focusLength < 1 || focusLength > 120) {
    focusLengthInput.value = "25";
  }
  if (!Number.isInteger(breakLength) || breakLength < 1 || breakLength > 30) {
    breakLengthInput.value = "5";
  }
  if (intervalId === null && mode !== "focus-complete" && mode !== "break-complete") {
    totalSeconds = currentDuration();
    remainingSeconds = totalSeconds;
    renderTimer();
  }
}

function updateTaskPreview() {
  focusTaskPreview.textContent = focusTaskInput.value.trim() || "Your next small win";
}

sessionCountDisplay.textContent = String(completedSessions);
renderTimer();
startButton.addEventListener("click", startTimer);
pauseButton.addEventListener("click", pauseTimer);
resetButton.addEventListener("click", resetTimer);
focusLengthInput.addEventListener("change", updateDuration);
breakLengthInput.addEventListener("change", updateDuration);
focusTaskInput.addEventListener("input", updateTaskPreview);
window.addEventListener("beforeunload", () => clearInterval(intervalId));
