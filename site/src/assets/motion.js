// Reveals sections and draws charts as they scroll into view. CSS does nothing unless the
// visitor allows motion; without IntersectionObserver everything is shown at once.
(function () {
  var targets = document.querySelectorAll(".section, .chart, .figure-num, .term, .chart-card");
  if (!("IntersectionObserver" in window)) {
    targets.forEach(function (t) { t.classList.add("in"); });
    return;
  }
  document.documentElement.classList.add("motion");
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      io.unobserve(e.target);
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
  targets.forEach(function (t) { io.observe(t); });
  // charts are drawn after their data arrives: stagger their marks row by row
  window.ruleproofStagger = function (root) {
    root.querySelectorAll(".mark").forEach(function (m, i) { m.style.setProperty("--d", Math.min(i * 35, 600) + "ms"); });
  };
})();
