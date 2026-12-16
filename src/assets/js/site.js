/* Robbins Loft Fitness — progressive enhancement only. All content is in the HTML. */
(function () {
  'use strict';

  /* Form endpoint: set this to the form service URL (e.g. a Resend-backed API route,
     Formspree or Web3Forms) when email delivery is connected. Until then the form
     validates and tells the visitor to call instead of silently dropping the message. */
  var FORM_ENDPOINT = '';

  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.menu-toggle');

  if (toggle && header) {
    toggle.addEventListener('click', function () {
      var open = header.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    header.querySelectorAll('.main-nav a').forEach(function (a) {
      a.addEventListener('click', function () {
        header.classList.remove('nav-open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  /* Fade-in of rate cards, matching the original's entrance animation. */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -10% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* Forms */
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  document.querySelectorAll('form.site-form').forEach(function (form) {
    var msg = form.parentNode.querySelector('.form-message');
    function say(text, isError) {
      if (!msg) return;
      msg.textContent = text;
      msg.classList.toggle('error', !!isError);
    }
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var ok = true;
      form.querySelectorAll('input[required]').forEach(function (input) {
        var v = input.value.trim();
        var bad = !v || (input.type === 'email' && !EMAIL_RE.test(v));
        input.classList.toggle('invalid', bad);
        if (bad) ok = false;
      });
      if (!ok) { say('Please fill in every field and enter a valid email address.', true); return; }
      if (form.querySelector('[name="_gotcha"]').value) return;

      if (!FORM_ENDPOINT) {
        say('Online sending is not available yet. Please call 989.720.2348 and we will set up your friend\u2019s free trial.', true);
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      var data = {};
      new FormData(form).forEach(function (v, k) { if (k !== '_gotcha') data[k] = v; });
      data.form = form.getAttribute('data-form');
      fetch(FORM_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(data)
      }).then(function (r) {
        if (!r.ok) throw new Error('send failed');
        say('Thanks for contacting us');
        form.reset();
        var to = form.getAttribute('data-redirect');
        if (to) setTimeout(function () { window.location.href = to; }, 1500);
      }).catch(function () {
        say('Sorry, something went wrong. Please call 989.720.2348.', true);
      }).then(function () { btn.disabled = false; });
    });
  });
})();
