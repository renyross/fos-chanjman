(() => {
  const link = document.getElementById('open-shared-page');
  const current = new URL(location.href);
  const target = new URL(link.href);
  const keys = ['lang', 'poste', 'departement', 'commune', 'section', 'tri', 'nom', 'vue', 'liste'];
  if (!target.searchParams.has('page')) keys.push('page', 'candidat');
  for (const key of keys) {
    const value = current.searchParams.get(key);
    if (value) target.searchParams.set(key, value);
  }
  target.hash = current.hash;
  link.href = target.href;
  if (window.parent !== window) {
    const address = { type: 'fcn-page-address', search: target.search, hash: target.hash };
    for (const origin of ['https://www.foschanjman.com', 'https://foschanjman.com']) {
      window.parent.postMessage(address, origin);
    }
  }
  location.replace(target.href);
})();
