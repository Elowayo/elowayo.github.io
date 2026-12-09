(function () {
  var toc = document.getElementById("toc");
  if (!toc) return;
  var isWide = window.matchMedia("(min-width: 900px)");
  var syncOpenState = function () { toc.open = isWide.matches; };
  syncOpenState();
  if (isWide.addEventListener) isWide.addEventListener("change", syncOpenState);
  else isWide.addListener(syncOpenState);
})();
