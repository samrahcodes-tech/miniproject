const STORAGE_KEY = "classwise-weekly-plan-v1";

const checkboxes = Array.from(document.querySelectorAll(".planner-check"));
const progressCount = document.querySelector("#progress-count");
const progressPercent = document.querySelector("#progress-percent");
const progressFill = document.querySelector("#progress-fill");
const resetButton = document.querySelector("#reset-plan");

function readSavedPlan() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    return saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
  } catch (error) {
    console.error("Could not read the saved weekly plan.", error);
    return {};
  }
}

function updateProgress() {
  const completed = checkboxes.filter((checkbox) => checkbox.checked).length;
  const percentage = checkboxes.length ? Math.round((completed / checkboxes.length) * 100) : 0;
  progressCount.textContent = `${completed} of ${checkboxes.length} actions done`;
  progressPercent.textContent = `${percentage}%`;
  progressFill.style.width = `${percentage}%`;
}

function savePlan() {
  const plan = Object.fromEntries(
    checkboxes.map((checkbox) => [checkbox.dataset.task, checkbox.checked]),
  );
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(plan));
  } catch (error) {
    console.error("Could not save the weekly plan in this browser.", error);
  }
  updateProgress();
}

const savedPlan = readSavedPlan();
checkboxes.forEach((checkbox) => {
  checkbox.checked = savedPlan[checkbox.dataset.task] === true;
  checkbox.addEventListener("change", savePlan);
});
updateProgress();

resetButton.addEventListener("click", () => {
  checkboxes.forEach((checkbox) => {
    checkbox.checked = false;
  });
  savePlan();
});
