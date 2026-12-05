(() => {
  const link = document.getElementById('open-shared-page');
  const current = new URL(location.href);
  const target = new URL(link.href);
  for (const key of ['lang', 'poste', 'departement', 'commune', 'section', 'tri', 'nom', 'vue', 'liste']) {
    const value = current.searchParams.get(key);
    if (value) target.searchParams.set(key, value);
  }
  target.hash = current.hash;
  link.href = target.href;
  location.replace(target.href);
})();
