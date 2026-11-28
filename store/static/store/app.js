(function () {
  var root = document.documentElement;
  try {
    if (localStorage.getItem('elderly') === '1') { root.classList.add('elderly'); }
  } catch (e) {}

  var btn = document.getElementById('elderlyToggle');
  function refreshLabel() {
    if (!btn) { return; }
    btn.textContent = root.classList.contains('elderly') ? 'Aa Elderly mode: ON' : 'Aa Elderly mode';
  }
  if (btn) {
    btn.addEventListener('click', function () {
      root.classList.toggle('elderly');
      try { localStorage.setItem('elderly', root.classList.contains('elderly') ? '1' : '0'); } catch (e) {}
      refreshLabel();
    });
  }
  refreshLabel();

  setTimeout(function () {
    var msgs = document.querySelectorAll('.msg');
    for (var i = 0; i < msgs.length; i++) { msgs[i].style.display = 'none'; }
  }, 5000);
})();
