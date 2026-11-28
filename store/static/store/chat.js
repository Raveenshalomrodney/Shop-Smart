(function () {
  var toggle = document.getElementById('chatToggle');
  var box = document.getElementById('chatBox');
  var closeBtn = document.getElementById('chatClose');
  var log = document.getElementById('chatLog');
  var form = document.getElementById('chatForm');
  var input = document.getElementById('chatInput');
  if (!toggle || !box || !log || !form || !input) { return; }

  var greeted = false;

  function addBubble(text, who) {
    var d = document.createElement('div');
    d.className = 'bubble ' + who;
    d.textContent = text;
    log.appendChild(d);
    log.scrollTop = log.scrollHeight;
  }

  function addProducts(list) {
    if (!list || !list.length) { return; }
    var wrap = document.createElement('div');
    wrap.className = 'chat-products';
    list.forEach(function (p) {
      var a = document.createElement('a');
      a.className = 'chat-product';
      a.href = p.url;
      a.textContent = p.emoji + ' ' + p.name + ' - Rs ' + p.price;
      wrap.appendChild(a);
    });
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
  }

  function csrf() {
    var el = form.querySelector('[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  }

  function ask(text) {
    text = (text || '').trim();
    if (!text) { return; }
    addBubble(text, 'me');
    var body = new URLSearchParams();
    body.append('message', text);
    fetch(form.getAttribute('data-url'), {
      method: 'POST',
      headers: { 'X-CSRFToken': csrf(), 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString()
    })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        addBubble(data.reply, 'bot');
        addProducts(data.products);
      })
      .catch(function () {
        addBubble('Sorry, something went wrong. Please try again.', 'bot');
      });
  }

  function openChat() {
    box.classList.add('open');
    if (!greeted) {
      addBubble('Hi! I am the ShopSmart assistant. I can track orders, show your cart, suggest products and answer questions.', 'bot');
      greeted = true;
    }
    input.focus();
  }

  toggle.addEventListener('click', function () {
    if (box.classList.contains('open')) { box.classList.remove('open'); } else { openChat(); }
  });
  closeBtn.addEventListener('click', function () { box.classList.remove('open'); });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = input.value;
    input.value = '';
    ask(t);
  });

  var chips = document.querySelectorAll('.chat-chips .chip');
  for (var i = 0; i < chips.length; i++) {
    chips[i].addEventListener('click', function () { ask(this.getAttribute('data-q')); });
  }
})();
