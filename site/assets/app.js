/* Zero-dependency, offline-compatible interactive catalog. */
(() => {
  'use strict';
  const data = window.TTT_CATALOG;
  if (!data || !Array.isArray(data.papers)) {
    document.getElementById('paper-list').textContent = 'Catalog data missing. Run python3 scripts/build.py.';
    return;
  }
  const $ = id => document.getElementById(id);
  // Local files link to nearby docs; deployed GitHub Pages links go back to their real repository.
  if (window.location.hostname.endsWith('.github.io')) {
    const owner = window.location.hostname.slice(0, -'.github.io'.length);
    const repo = decodeURIComponent(window.location.pathname.split('/').filter(Boolean)[0] || owner + '.github.io');
    const base = 'https://github.com/' + encodeURIComponent(owner) + '/' + encodeURIComponent(repo);
    document.querySelectorAll('[data-repo-file]').forEach(el => {
      el.href = base + '/blob/main/' + el.dataset.repoFile;
    });
    const repoLink = $('repo-link');
    if (repoLink) repoLink.href = base;
  }
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeURL = input => {
    try { const u = new URL(input); return u.protocol === 'https:' ? u.href : ''; }
    catch (_) { return ''; }
  };
  const controls = ['search','filter-category','filter-track','filter-year','filter-code','sort','featured-only'];
  const descriptions = {
    'Architecture & Fast Weights': ['⌘','Memory design & update rules'],
    'Efficient & Parallel TTT': ['↗','Compute, kernels & scheduling'],
    'End-to-End & In-Place': ['◈','Adaptation for language models'],
    'Theory & Analysis': ['∑','Mechanisms & mathematical views'],
    'Applications': ['◉','Video, agents & beyond'],
    'Foundations & TTA': ['◎','Where it all began'],
    'Related Neural Memory': ['◇','Important neighboring ideas']
  };
  const stats = data.stats;
  $('count-all').textContent = stats.total;
  $('count-core').textContent = stats.core;
  $('count-code').textContent = stats.code;
  const years = Object.keys(stats.years).sort().reverse();
  $('count-years').textContent = years.length;
  $('year-footer').textContent = new Date().getFullYear();
  for (const c of data.categories) $('filter-category').add(new Option(c, c));
  for (const y of years) $('filter-year').add(new Option(y, y));
  const grid = $('category-grid');
  for (const category of data.categories) {
    const [icon, desc] = descriptions[category] ?? ['✳','Research direction'];
    const num = stats.categories[category] || 0;
    const btn = document.createElement('button');
    btn.type = 'button';btn.className = 'category-card';
    btn.innerHTML = `<span class="cat-top"><span class="cat-icon">${icon}</span><span class="cat-count">${num.toString().padStart(2,'0')} papers</span></span><span><span class="cat-title">${esc(category)}</span><span class="cat-desc" style="display:block">${esc(desc)}</span></span>`;
    btn.addEventListener('click', () => { $('filter-category').value = category; render(); $('explore').scrollIntoView({behavior:'smooth'}); });
    grid.append(btn);
  }
  function reset() {
    $('search').value = ''; $('filter-category').value = 'all'; $('filter-track').value = 'all';
    $('filter-year').value = 'all'; $('filter-code').value = 'all'; $('sort').value = 'new';
    $('featured-only').checked = false;render();
  }
  $('reset').addEventListener('click',reset);
  $('empty-reset').addEventListener('click',reset);
  for (const id of controls) $(id).addEventListener(id === 'search' ? 'input':'change', render);
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { e.preventDefault(); $('search').focus(); }
    if (e.key === 'Escape' && document.activeElement === $('search')) $('search').blur();
  });
  function paperMarkup(p) {
    const href = safeURL(p.paper || (p.arxiv ? `https://arxiv.org/abs/${p.arxiv}` : ''));
    const code = safeURL(p.code || '');
    const project = safeURL(p.project || '');
    const links = `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">Paper ↗</a>`+
      (code ? `<a href="${esc(code)}" target="_blank" rel="noopener noreferrer">Code ↗</a>` : '') +
      (project ? `<a href="${esc(project)}" target="_blank" rel="noopener noreferrer">Project ↗</a>` : '');
    const tags = (p.tags || []).slice(0,4).map(t=>`<span class="tag">#${esc(t)}</span>`).join('');
    const star = p.featured ? '<span class="star" title="Editorial must-read, not a performance ranking">✦ Must read</span><span class="dotsep">·</span>' : '';
    return `<article class="paper" id="paper-${esc(p.id)}"><span class="paper-date">${esc(p.date)}</span><div>
      <div class="paper-top"><a class="paper-title" href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(p.title)}</a><div class="paper-links">${links}</div></div>
      <p class="paper-summary">${esc(p.summary)}</p><div class="paper-meta">${star}<span>${esc(p.authors)}</span><span class="dotsep">·</span><span>${esc(p.venue)}</span><span class="pill ${esc(p.track)}">${esc(p.track)}</span>${tags}</div></div></article>`;
  }
  function render() {
    const query = $('search').value.trim().toLocaleLowerCase();
    const cat = $('filter-category').value, track = $('filter-track').value;
    const year = $('filter-year').value, code = $('filter-code').value;
    const featured = $('featured-only').checked;
    let results = data.papers.filter(p => {
      if (cat !== 'all' && p.category !== cat) return false;
      if (track !== 'all' && p.track !== track) return false;
      if (year !== 'all' && !p.date.startsWith(year)) return false;
      if (code === 'yes' && !p.code) return false;
      if (featured && !p.featured) return false;
      if (!query) return true;
      return [p.title,p.authors,p.summary,p.category,p.venue,(p.tags||[]).join(' ')].join(' ').toLocaleLowerCase().includes(query);
    });
    const sort = $('sort').value;
    if (sort === 'title') results.sort((a,b)=>a.title.localeCompare(b.title));
    else if (sort === 'old') results.sort((a,b)=>a.date.localeCompare(b.date));
    else results.sort((a,b)=>b.date.localeCompare(a.date));
    $('result-count').textContent = `${results.length} ${results.length===1 ? 'paper' : 'papers'}`;
    $('results-hint').textContent = cat === 'all' ? ' across all research areas' : ` in ${cat}`;
    $('paper-list').innerHTML = results.map(paperMarkup).join('');
    $('empty-state').hidden = results.length !== 0;
  }
  render();
})();
