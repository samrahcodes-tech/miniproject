const carousel = document.querySelector("[data-insight-carousel]");

if (carousel) {
  const slides = Array.from(carousel.querySelectorAll("[data-insight-slide]"));
  const dots = Array.from(carousel.querySelectorAll("[data-slide-to]"));
  const count = carousel.querySelector("[data-slide-count]");
  const previous = carousel.querySelector("[data-slide-previous]");
  const next = carousel.querySelector("[data-slide-next]");
  let activeIndex = 0;

  function showSlide(index) {
    activeIndex = (index + slides.length) % slides.length;
    slides.forEach((slide, slideIndex) => {
      slide.hidden = slideIndex !== activeIndex;
    });
    dots.forEach((dot, dotIndex) => {
      const selected = dotIndex === activeIndex;
      dot.classList.toggle("selected", selected);
      dot.setAttribute("aria-current", String(selected));
    });
    count.textContent = String(activeIndex + 1).padStart(2, "0");
  }

  previous.addEventListener("click", () => showSlide(activeIndex - 1));
  next.addEventListener("click", () => showSlide(activeIndex + 1));
  dots.forEach((dot) => {
    dot.addEventListener("click", () => showSlide(Number(dot.dataset.slideTo)));
  });
}
