// Plays the hero figure once, when it is on screen. With reduced motion the CSS skips it.
(function () {
  var fig = document.getElementById("setfig");
  if (!fig) return;
  if (!("IntersectionObserver" in window)) { fig.classList.add("play"); return; }
  var io = new IntersectionObserver(function (entries) {
    if (entries.some(function (e) { return e.isIntersecting; })) { fig.classList.add("play"); io.disconnect(); }
  }, { threshold: 0.35 });
  io.observe(fig);
})();
