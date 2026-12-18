(function () {
  'use strict';

  const CLE_CHOIX = 'cookies';
  const DUREE_CHOIX = 182 * 24 * 60 * 60 * 1000; // 6 mois
  const ID_ANALYTICS = 'G-769XGDJT59';
  const ID_TAG_MANAGER = 'GTM-NXSDFX3G';
  const URL_CARTE = 'https://www.google.com/maps?cid=11409100002465488129&z=16&output=embed';

  const $ = (id) => document.getElementById(id);
  /* Textes traduits, posés sur <html> par _src/build.py à partir de _src/langues/*.json */
  const TXT = document.documentElement.dataset;

  /* Choix de langue mémorisé quand on utilise le sélecteur de langue */
  document.querySelectorAll('[data-langue]').forEach((lien) => {
    lien.addEventListener('click', () => {
      try {
        localStorage.setItem('langue', lien.dataset.langue);
      } catch (e) { /* stockage indisponible */ }
    });
  });

  /* Menu sur téléphone et tablette */
  const burger = $('burger');
  const ouvrirMenu = (ouvert) => {
    if (burger) burger.setAttribute('aria-expanded', ouvert);
  };
  if (burger) {
    burger.addEventListener('click', () => ouvrirMenu(burger.getAttribute('aria-expanded') !== 'true'));
    document.addEventListener('click', (e) => {
      if (!e.target.closest('.top')) ouvrirMenu(false);
    });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape' || burger.getAttribute('aria-expanded') !== 'true') return;
      ouvrirMenu(false);
      burger.focus();
    });
  }

  /* Les liens internes défilent sans laisser d'ancre dans l'adresse :
     actualiser la page ou changer de langue ramène ainsi en haut */
  document.addEventListener('click', (e) => {
    const lien = e.target.closest('a[href^="#"]');
    if (!lien || e.ctrlKey || e.metaKey || e.shiftKey) return;
    const cible = $(lien.getAttribute('href').slice(1));
    if (!cible) return;
    e.preventDefault();
    ouvrirMenu(false);
    cible.scrollIntoView();
    cible.tabIndex = -1;
    cible.focus({ preventScroll: true });
  });
  const navigation = performance.getEntriesByType('navigation')[0];
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  if (navigation && navigation.type === 'reload') {
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  /* Année du copyright */
  document.querySelectorAll('.annee').forEach((e) => {
    e.textContent = new Date().getFullYear();
  });

  /* Carte Google Maps */
  function afficherCarte() {
    const carte = $('carte');
    if (!carte || carte.querySelector('iframe')) return;
    const iframe = document.createElement('iframe');
    iframe.src = URL_CARTE + '&hl=' + TXT.hl;
    iframe.title = TXT.carte;
    iframe.loading = 'lazy';
    iframe.allowFullscreen = true;
    iframe.referrerPolicy = 'no-referrer-when-downgrade';
    carte.replaceChildren(iframe);
  }
  if ($('voir-carte')) $('voir-carte').addEventListener('click', afficherCarte);

  /* Mesure d'audience, chargée uniquement après accord */
  let mesureChargee = false;
  function chargerScript(src) {
    const s = document.createElement('script');
    s.async = true;
    s.src = src;
    document.head.append(s);
  }
  function chargerMesure() {
    if (mesureChargee) return;
    mesureChargee = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    /* Mode de consentement Google v2 : mesure d'audience acceptée, publicité toujours refusée */
    window.gtag('consent', 'default', {
      analytics_storage: 'denied',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied'
    });
    window.gtag('consent', 'update', { analytics_storage: 'granted' });
    window.gtag('js', new Date());
    window.gtag('config', ID_ANALYTICS);
    window.dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    chargerScript('https://www.googletagmanager.com/gtag/js?id=' + ID_ANALYTICS);
    chargerScript('https://www.googletagmanager.com/gtm.js?id=' + ID_TAG_MANAGER);
  }
  function supprimerCookiesMesure() {
    const domaine = location.hostname.replace(/^www\./, '');
    document.cookie.split(';').map((c) => c.split('=')[0].trim()).filter((n) => /^_g(a|id|at|cl)/.test(n)).forEach((n) => {
      ['', '; domain=.' + domaine].forEach((d) => {
        document.cookie = n + '=; Max-Age=0; path=/' + d;
      });
    });
  }

  /* Choix des cookies */
  function lireChoix() {
    try {
      const c = JSON.parse(localStorage.getItem(CLE_CHOIX));
      return c && Date.now() - c.date < DUREE_CHOIX ? c.accord : null;
    } catch (e) {
      return null;
    }
  }
  /* Le premier écran laisse la place au bandeau tant qu'il est affiché */
  function ajusterEcran() {
    const bandeau = $('cookies');
    const infos = bandeau.querySelector('details');
    if (infos.open) return;
    document.documentElement.style.setProperty('--bandeau', bandeau.offsetHeight + 'px');
  }
  function afficherBandeau(visible) {
    $('cookies').hidden = !visible;
    ajusterEcran();
  }
  window.addEventListener('resize', ajusterEcran);
  if (document.fonts) document.fonts.ready.then(ajusterEcran);
  function choisir(accord) {
    try {
      localStorage.setItem(CLE_CHOIX, JSON.stringify({ accord: accord, date: Date.now() }));
    } catch (e) { /* stockage indisponible : le choix vaut pour cette page */ }
    $('cookies').querySelector('details').open = false;
    afficherBandeau(false);
    if (accord) {
      chargerMesure();
      afficherCarte();
    } else {
      supprimerCookiesMesure();
      if (mesureChargee) location.reload();
    }
  }
  $('accepter').addEventListener('click', () => choisir(true));
  $('refuser').addEventListener('click', () => choisir(false));
  $('gerer-cookies').addEventListener('click', () => {
    afficherBandeau(true);
    $('refuser').focus();
  });

  const choix = lireChoix();
  if (choix === null) {
    afficherBandeau(true);
  } else if (choix) {
    chargerMesure();
    afficherCarte();
  }

  /* Bouton fixe sur téléphone, affiché une fois l'accueil dépassé */
  if ($('barre') && 'IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => {
      $('barre').classList.toggle('off', e.isIntersecting);
    }).observe($('accueil'));
  }

  /* Galerie */
  const galerie = $('galerie');
  const visionneuse = $('visionneuse');
  if (galerie && visionneuse && visionneuse.showModal) {
    const photos = [...galerie.querySelectorAll('a')];
    const image = visionneuse.querySelector('img');
    const legende = visionneuse.querySelector('p');
    let n = 0;
    const montrer = (i) => {
      n = (i + photos.length) % photos.length;
      image.src = photos[n].href;
      image.alt = photos[n].querySelector('img').alt;
      legende.textContent = photos[n].querySelector('span').textContent + ', ' + (n + 1) + TXT.sur + photos.length;
    };
    galerie.addEventListener('click', (e) => {
      const lien = e.target.closest('a');
      if (!lien || e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      montrer(photos.indexOf(lien));
      visionneuse.showModal();
    });
    $('precedente').addEventListener('click', () => montrer(n - 1));
    $('suivante').addEventListener('click', () => montrer(n + 1));
    $('fermer').addEventListener('click', () => visionneuse.close());
    visionneuse.addEventListener('click', (e) => {
      if (e.target === visionneuse) visionneuse.close();
    });
    visionneuse.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') montrer(n - 1);
      if (e.key === 'ArrowRight') montrer(n + 1);
    });
  }
})();
