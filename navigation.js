(() => {
  const header = document.querySelector('.site-header');
  if (!header) return;
  const toggle = header.querySelector('.menu-toggle');
  const navigation = document.getElementById('main-navigation');
  if (!toggle || !navigation) return;
  const compact = window.matchMedia('(max-width: 1280px)');
  const disclosures = [...navigation.querySelectorAll('.nav-disclosure')];
  const backToTop = document.querySelector('.scroll-button');
  const updateBackToTop = () => {
    if (!backToTop) return;
    const scrollPosition = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
    backToTop.classList.toggle('is-visible', scrollPosition > 180);
  };
  updateBackToTop();
  window.addEventListener('scroll', updateBackToTop, { passive: true });

  function closeDisclosures(except = null) {
    for (const disclosure of disclosures) {
      if (disclosure !== except) disclosure.open = false;
    }
  }
  function setOpen(open, restoreFocus = false) {
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
    if (!open) closeDisclosures();
    if (restoreFocus) toggle.focus();
  }

  for (const disclosure of disclosures) {
    disclosure.querySelector('summary').addEventListener('click', () => {
      if (!disclosure.open) closeDisclosures(disclosure);
    });
  }
  toggle.addEventListener('click', () => {
    setOpen(toggle.getAttribute('aria-expanded') !== 'true');
  });
  header.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    const expanded = disclosures.find(disclosure => disclosure.open);
    if (expanded) {
      expanded.open = false;
      expanded.querySelector('summary').focus();
      event.preventDefault();
    } else if (compact.matches && toggle.getAttribute('aria-expanded') === 'true') {
      setOpen(false, true);
      event.preventDefault();
    }
  });
  navigation.addEventListener('click', (event) => {
    const link = event.target.closest('a');
    if (!link) return;
    const clickedDisclosure = link.closest('.nav-disclosure');
    const url = new URL(link.href, window.location.href);
    const samePageHash = url.origin === window.location.origin && url.pathname === window.location.pathname && url.search === window.location.search && url.hash.length > 1;
    // Restore focus before closing a disclosure if the link targets this page.
    if (samePageHash) {
      const target = document.getElementById(url.hash.slice(1));
      if (target) {
        const hadTabindex = target.hasAttribute('tabindex');
        if (!hadTabindex) target.setAttribute('tabindex', '-1');
        target.focus({ preventScroll: true });
        if (!hadTabindex) target.addEventListener('blur', () => target.removeAttribute('tabindex'), { once: true });
      } else if (clickedDisclosure) clickedDisclosure.querySelector('summary').focus();
    }
    closeDisclosures();
    if (compact.matches) setOpen(false);
  });
  document.addEventListener('click', (event) => {
    if (!header.contains(event.target)) setOpen(false);
    else if (!event.target.closest('.nav-disclosure, .menu-toggle')) closeDisclosures();
  });
  header.addEventListener('focusout', (event) => {
    if (event.relatedTarget && !header.contains(event.relatedTarget)) setOpen(false);
  });
  compact.addEventListener('change', () => {
    const active = document.activeElement;
    const activeDisclosure = active?.closest('.nav-disclosure');
    setOpen(false);
    if (compact.matches && navigation.contains(active)) toggle.focus();
    if (!compact.matches && (active === toggle || activeDisclosure)) navigation.querySelector('summary').focus();
  });
  toggle.hidden = false;
  header.classList.add('navigation-ready');
})();
