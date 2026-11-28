(function () {
  var root = document.getElementById('voiceRoot');
  if (!root) { return; }

  var url = root.getAttribute('data-url');
  var micBtn = document.getElementById('micBtn');
  var statusEl = document.getElementById('voiceStatus');
  var heardEl = document.getElementById('heard');
  var resultEl = document.getElementById('voiceResult');
  var langSel = document.getElementById('langSel');
  var typedForm = document.getElementById('typedForm');
  var typedInput = document.getElementById('typedInput');

  function csrf() {
    var el = root.querySelector('[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  }

  function line(text, cls) {
    var d = document.createElement('div');
    d.className = 'vr-line ' + cls;
    d.textContent = text;
    resultEl.appendChild(d);
  }

  function send(text) {
    text = (text || '').trim();
    if (!text) { return; }
    heardEl.textContent = '"' + text + '"';
    statusEl.textContent = 'Adding to your cart...';
    resultEl.innerHTML = '';

    var body = new URLSearchParams();
    body.append('text', text);
    fetch(url, {
      method: 'POST',
      headers: { 'X-CSRFToken': csrf(), 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString()
    })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        data.added.forEach(function (a) { line('✓ Added ' + a, 'vr-ok'); });
        data.unsure.forEach(function (u) { line('? Did you mean ' + u + '?', 'vr-warn'); });
        data.missing.forEach(function (m) { line('✗ Could not find "' + m + '"', 'vr-bad'); });
        statusEl.textContent = data.message;
        var badge = document.getElementById('cartCount');
        if (badge) { badge.textContent = data.cart_count; }
      })
      .catch(function () {
        statusEl.textContent = 'Something went wrong. Please try again.';
      });
  }

  // Typed fallback and example chips
  typedForm.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = typedInput.value;
    typedInput.value = '';
    send(t);
  });
  var examples = document.querySelectorAll('.example');
  for (var i = 0; i < examples.length; i++) {
    examples[i].addEventListener('click', function () { send(this.textContent); });
  }

  // Speech recognition (Chrome / Edge)
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    statusEl.textContent = 'Voice input needs Google Chrome or Microsoft Edge. You can type your order below.';
    micBtn.disabled = true;
    return;
  }

  var rec = new SR();
  rec.continuous = false;
  rec.interimResults = false;
  rec.maxAlternatives = 1;

  micBtn.addEventListener('click', function () {
    rec.lang = langSel.value;
    try { rec.start(); } catch (e) { /* already listening */ }
  });
  rec.onstart = function () {
    micBtn.classList.add('listening');
    statusEl.textContent = 'Listening... speak now';
  };
  rec.onresult = function (event) {
    send(event.results[0][0].transcript);
  };
  rec.onerror = function (event) {
    if (event.error === 'not-allowed') {
      statusEl.textContent = 'Microphone permission is blocked. Allow the mic in your browser, or type your order below.';
    } else if (event.error === 'no-speech') {
      statusEl.textContent = 'I did not hear anything. Tap the mic and try again.';
    } else {
      statusEl.textContent = 'Could not listen (' + event.error + '). You can type your order below.';
    }
  };
  rec.onend = function () { micBtn.classList.remove('listening'); };
})();
