(function () {
  var radios = document.querySelectorAll('input[name=payment_method]');
  var sections = document.querySelectorAll('.pay-section');

  function refresh() {
    var chosen = '';
    var i;
    for (i = 0; i < radios.length; i++) {
      if (radios[i].checked) { chosen = radios[i].value; }
      if (radios[i].parentNode) {
        if (radios[i].checked) { radios[i].parentNode.classList.add('selected'); }
        else { radios[i].parentNode.classList.remove('selected'); }
      }
    }
    for (i = 0; i < sections.length; i++) {
      sections[i].style.display = (sections[i].getAttribute('data-method') === chosen) ? 'block' : 'none';
    }
  }

  for (var i = 0; i < radios.length; i++) {
    radios[i].addEventListener('change', refresh);
  }
  refresh();

  var demo = document.getElementById('demoCard');
  if (demo) {
    demo.addEventListener('click', function () {
      document.getElementById('id_card_number').value = '4111 1111 1111 1111';
      document.getElementById('id_card_name').value = 'Demo Customer';
      document.getElementById('id_card_expiry').value = '12/30';
      document.getElementById('id_card_cvv').value = '123';
    });
  }
})();
