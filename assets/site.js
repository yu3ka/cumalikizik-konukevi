/* No framework or external animation library: all interaction stays on this page. */
(() => {
  'use strict';

  const root = document.documentElement;
  const header = document.querySelector('#nav');
  const menu = document.querySelector('#primary-menu');
  const menuButton = document.querySelector('.menu-toggle');
  const menuMedia = matchMedia('(max-width: 1100px)');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const motionButton = document.querySelector('.motion-toggle');
  const form = document.querySelector('#booking-form');
  const checkIn = document.querySelector('#in');
  const checkOut = document.querySelector('#out');
  const guests = document.querySelector('#guests');
  const result = document.querySelector('#booking-result');
  const progress = document.querySelector('.scroll-progress');
  const backTop = document.querySelector('.back-top');
  const navLinks = [...menu.querySelectorAll('a')];
  let language = 'tr';
  let paused = false;
  let revealObserver;
  let submitted = false;
  let selectedStay = null;
  const errors = new Map();

  const copy = {
    tr: {
      title: 'Cumalıkızık Konukevi · Tarihi köyde pansiyon',
      description: "Bursa Cumalıkızık'ta restore edilmiş bir köy evinde konaklama tasarımı. Odalar, köy kahvaltısı ve köy gezisi.",
      openMenu: 'Menüyü aç', closeMenu: 'Menüyü kapat',
      pause: 'Hareketi durdur', resume: 'Hareketi başlat',
      arrival: 'Lütfen giriş tarihinizi seçin.', departure: 'Lütfen çıkış tarihinizi seçin.',
      past: 'Bugün veya daha ileri bir giriş tarihi seçin.',
      order: 'Çıkış tarihi giriş tarihinden en az bir gün sonra olmalı.',
      stay: (dates, nights, count) => `${dates} · ${nights} gece · ${count} kişi`,
    },
    en: {
      title: 'Cumalıkızık Guesthouse · Stay in a historic village',
      description: 'A guesthouse website design in Cumalıkızık, Bursa. Discover the rooms, village breakfast and village walk.',
      openMenu: 'Open menu', closeMenu: 'Close menu',
      pause: 'Pause motion', resume: 'Resume motion',
      arrival: 'Please choose a check-in date.', departure: 'Please choose a check-out date.',
      past: 'Choose today or a future check-in date.',
      order: 'Check-out must be at least one day after check-in.',
      stay: (dates, nights, count) => `${dates} · ${nights} ${nights === 1 ? 'night' : 'nights'} · ${count} ${count === 1 ? 'guest' : 'guests'}`,
    },
  };

  function readPreference(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  }
  function savePreference(key, value) {
    try { localStorage.setItem(key, value); } catch { /* Storage may be disabled. */ }
  }
  function motionAllowed() { return !reducedMotion.matches && !paused; }

  // Capture the original text nodes once; translating never replaces icons or links.
  const textTranslations = [...document.querySelectorAll('[data-en]')].map(element => {
    const node = [...element.childNodes].find(child => child.nodeType === Node.TEXT_NODE && child.textContent.trim());
    return { element, node, tr: element.dataset.tr || node?.textContent || '', en: element.dataset.en };
  });
  const attributeTranslations = [...document.querySelectorAll('[data-en-aria-label]')].map(element => ({
    element, tr: element.getAttribute('aria-label'), en: element.dataset.enAriaLabel,
  }));

  function updateMotionLabel() {
    motionButton.setAttribute('aria-pressed', String(paused));
    motionButton.querySelector('span').textContent = copy[language][paused ? 'resume' : 'pause'];
  }
  function updateMenuLabel() {
    menuButton.setAttribute('aria-label', copy[language][menuButton.getAttribute('aria-expanded') === 'true' ? 'closeMenu' : 'openMenu']);
  }
  function renderErrors() {
    for (const input of [checkIn, checkOut]) {
      const error = document.querySelector(`#${input.id}-error`);
      const key = errors.get(input);
      error.textContent = key ? copy[language][key] : '';
      error.hidden = !key;
      if (key) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
    }
  }
  function localDate(date) {
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
  }
  function dateValue(value) { return new Date(`${value}T12:00:00`); }
  function nextDate(value) {
    const date = dateValue(value);
    date.setDate(date.getDate() + 1);
    return localDate(date);
  }
  function dateNumber(value) {
    const [year, month, day] = value.split('-').map(Number);
    return Date.UTC(year, month - 1, day);
  }
  function renderStay() {
    if (!selectedStay) return;
    const locale = language === 'tr' ? 'tr-TR' : 'en-GB';
    const format = new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'long', year: 'numeric' });
    const dates = `${format.format(dateValue(selectedStay.arrival))} – ${format.format(dateValue(selectedStay.departure))}`;
    const nights = Math.round((dateNumber(selectedStay.departure) - dateNumber(selectedStay.arrival)) / 86400000);
    result.querySelector('.booking-summary').textContent = copy[language].stay(dates, nights, Number(selectedStay.guests));
  }
  function setLanguage(value, userAction = false) {
    language = value === 'en' ? 'en' : 'tr';
    root.lang = language;
    document.title = copy[language].title;
    document.querySelector('meta[name="description"]').content = copy[language].description;
    for (const entry of textTranslations) {
      if (entry.node) entry.node.textContent = entry[language];
    }
    for (const entry of attributeTranslations) entry.element.setAttribute('aria-label', entry[language]);
    for (const button of document.querySelectorAll('[data-lang]')) {
      const active = button.dataset.lang === language;
      button.classList.toggle('on', active);
      button.setAttribute('aria-pressed', String(active));
    }
    for (const price of document.querySelectorAll('[data-price]')) {
      price.textContent = `${new Intl.NumberFormat(language === 'tr' ? 'tr-TR' : 'en-GB').format(Number(price.dataset.price))} TL`;
    }
    updateMenuLabel();
    updateMotionLabel();
    renderErrors();
    renderStay();
    if (userAction) {
      savePreference('cumalikizik:lang', language);
      try {
        const url = new URL(location.href);
        url.searchParams.set('lang', language);
        history.replaceState(null, '', url);
      } catch { /* A local file or a restricted browser may reject history changes. */ }
      if (motionAllowed()) document.querySelector('main').animate([{ opacity: .7 }, { opacity: 1 }], { duration: 180 });
    }
  }

  function setMenu(open, returnFocus = false) {
    const expanded = menuMedia.matches && open;
    header.classList.toggle('menu-open', expanded);
    menuButton.setAttribute('aria-expanded', String(expanded));
    menu.inert = menuMedia.matches && !expanded;
    if (menuMedia.matches) menu.setAttribute('aria-hidden', String(!expanded));
    else menu.removeAttribute('aria-hidden');
    updateMenuLabel();
    if (returnFocus) menuButton.focus();
  }
  menuButton.addEventListener('click', () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true'));
  menuButton.addEventListener('keydown', event => {
    if (menuMedia.matches && event.key === 'ArrowDown') {
      event.preventDefault();
      setMenu(true);
      requestAnimationFrame(() => {
        if (header.classList.contains('menu-open')) navLinks[0].focus();
      });
    } else if (menuMedia.matches && event.key === 'Tab' && !event.shiftKey && header.classList.contains('menu-open')) {
      event.preventDefault();
      navLinks[0].focus();
    }
  });
  menu.addEventListener('keydown', event => {
    if (!menuMedia.matches || event.key !== 'Tab') return;
    if (event.shiftKey && document.activeElement === navLinks[0]) {
      event.preventDefault();
      menuButton.focus();
    } else if (!event.shiftKey && document.activeElement === navLinks[navLinks.length - 1]) {
      event.preventDefault();
      setMenu(false);
      document.querySelector('.hero-actions a').focus();
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && header.classList.contains('menu-open')) setMenu(false, true);
  });
  document.addEventListener('pointerdown', event => {
    if (!header.contains(event.target)) setMenu(false);
  });
  document.addEventListener('focusin', event => {
    if (!header.contains(event.target)) setMenu(false);
    event.target.closest('.reveal')?.classList.add('in');
  });
  menuMedia.addEventListener('change', () => {
    const focusWasInMenu = menu.contains(document.activeElement);
    setMenu(false);
    if (menuMedia.matches && focusWasInMenu) menuButton.focus();
  });
  setMenu(false);
  root.classList.add('js-menu');

  for (const button of document.querySelectorAll('[data-lang]')) {
    button.addEventListener('click', () => setLanguage(button.dataset.lang, true));
  }
  const requestedLanguage = new URLSearchParams(location.search).get('lang');
  const storedLanguage = readPreference('cumalikizik:lang') || readPreference('lang');
  setLanguage(['tr', 'en'].includes(requestedLanguage) ? requestedLanguage : storedLanguage);

  // Keep semantic anchor links and focus, without exposing section IDs in the URL.
  function clearSectionHash() {
    if (!location.hash) return;
    try { history.replaceState(history.state, '', location.pathname + location.search); }
    catch { /* Navigation still works if the browser restricts URL changes. */ }
  }
  function scrollToSection(target, instant = false) {
    setMenu(false);
    target.classList.add('in');
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
    target.scrollIntoView({ behavior: !instant && motionAllowed() ? 'smooth' : 'instant', block: 'start' });
    clearSectionHash();
  }
  let initialSection = document.getElementById(location.hash.slice(1));
  clearSectionHash();
  addEventListener('hashchange', clearSectionHash);
  for (const link of document.querySelectorAll('a[href^="#"]')) {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const target = document.getElementById(link.getAttribute('href').slice(1));
      if (!target) return;
      event.preventDefault();
      initialSection = null;
      scrollToSection(target);
    });
  }
  if (initialSection) {
    const alignInitialSection = () => {
      document.fonts.ready.then(() => requestAnimationFrame(() => {
        if (initialSection) scrollToSection(initialSection, true);
      }));
    };
    if (document.readyState === 'complete') alignInitialSection();
    else addEventListener('load', alignInitialSection, { once: true });
  }

  const reveals = [...document.querySelectorAll('.reveal')];
  function showAllReveals() {
    reveals.forEach(element => element.classList.add('in'));
    root.classList.remove('motion-ready');
    revealObserver?.disconnect();
  }
  function setPaused(value) {
    paused = value;
    root.classList.toggle('motion-paused', paused);
    updateMotionLabel();
    if (paused) showAllReveals();
  }
  setPaused(readPreference('cumalikizik:motion-paused') === 'true');
  motionButton.addEventListener('click', () => {
    setPaused(!paused);
    savePreference('cumalikizik:motion-paused', String(paused));
  });
  reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) showAllReveals();
  });
  if ('IntersectionObserver' in window && motionAllowed()) {
    revealObserver = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          revealObserver.unobserve(entry.target);
        }
      }
    }, { threshold: .08, rootMargin: '0px 0px -24px 0px' });
    reveals.forEach(element => revealObserver.observe(element));
    root.classList.add('motion-ready');
  }

  if ('IntersectionObserver' in window) {
    const sectionObserver = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        for (const link of navLinks) {
          if (link.hash === `#${entry.target.id}`) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        }
      }
    }, { rootMargin: '-100px 0px -55% 0px', threshold: 0 });
    navLinks.forEach(link => {
      const section = document.querySelector(link.hash);
      if (section) sectionObserver.observe(section);
    });
  }

  let maxScroll = 1;
  let framePending = false;
  function paintScroll() {
    const y = scrollY;
    const isBackVisible = y > 600;
    header.classList.toggle('scrolled', y > 24);
    progress.style.transform = `scaleX(${Math.min(1, Math.max(0, y / maxScroll))})`;
    backTop.setAttribute('aria-hidden', String(!isBackVisible));
    backTop.tabIndex = isBackVisible ? 0 : -1;
    framePending = false;
  }
  function scheduleScroll() {
    if (!framePending) { framePending = true; requestAnimationFrame(paintScroll); }
  }
  function measurePage() {
    maxScroll = Math.max(1, document.documentElement.scrollHeight - innerHeight);
    scheduleScroll();
  }
  addEventListener('scroll', scheduleScroll, { passive: true });
  addEventListener('resize', measurePage, { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(measurePage).observe(document.querySelector('main'));
  if ('ResizeObserver' in window) {
    new ResizeObserver(entries => {
      const height = entries[0].borderBoxSize?.[0]?.blockSize ?? header.getBoundingClientRect().height;
      root.style.setProperty('--header-height', `${Math.ceil(height)}px`);
    }).observe(header);
  }
  measurePage();

  function updateDateLimits() {
    checkIn.min = localDate(new Date());
    checkOut.min = checkIn.value && checkIn.value >= checkIn.min ? nextDate(checkIn.value) : nextDate(checkIn.min);
  }
  function validateStay() {
    updateDateLimits();
    errors.clear();
    if (!checkIn.value) errors.set(checkIn, 'arrival');
    else if (checkIn.value < checkIn.min) errors.set(checkIn, 'past');
    if (!checkOut.value) errors.set(checkOut, 'departure');
    else if (checkOut.value < checkOut.min) errors.set(checkOut, 'order');
    renderErrors();
    return errors.size === 0;
  }
  updateDateLimits();
  for (const input of [checkIn, checkOut, guests]) {
    input.addEventListener('input', () => {
      updateDateLimits();
      selectedStay = null;
      result.hidden = true;
      if (submitted) validateStay();
    });
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    submitted = true;
    if (!validateStay()) {
      result.hidden = true;
      errors.keys().next().value.focus();
      return;
    }
    selectedStay = { arrival: checkIn.value, departure: checkOut.value, guests: guests.value };
    result.hidden = false;
    renderStay();
    result.tabIndex = -1;
    result.focus({ preventScroll: true });
    result.scrollIntoView({ behavior: motionAllowed() ? 'smooth' : 'instant', block: 'nearest' });
  });
  form.querySelector('[type="submit"]').disabled = false;
})();
