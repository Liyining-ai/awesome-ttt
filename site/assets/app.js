(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const data = window.TTT_CATALOG;
  if (!data?.items) {
    $('list').textContent = 'Missing catalog. Run python scripts/build.py.';
    return;
  }

  // Project a small loss surface. Draw back to front so the nearest ridge hides the grid behind it.
  function landscape() {
    function project(u, v) {
      const peak = (x, y, w, d) => Math.exp(-(((u - x) / w) ** 2 + ((v - y) / d) ** 2));
      const z = 107 * peak(.23, -.2, .4, .57) + 53 * peak(-.68, .08, .38, .55)
        + 32 * peak(.88, .8, .32, .6) - 9 * peak(-.2, .5, .35, .45);
      return [(217 + 149 * u + 59 * v).toFixed(2), (128 + 41 * v - 17 * u - z).toFixed(2)];
    }
    const row = v => Array.from({length: 49}, (_, i) => project(i / 24 - 1, v));
    let prior = row(-1);
    let mesh = '<g class="mesh">';
    for (let j = 1; j <= 30; j++) {
      const pts = row(j / 15 - 1);
      const grid = pts.map((pt, i) => 'M' + prior[i] + 'L' + pt).join('');
      mesh += '<path stroke="none" fill="var(--bg)" d="M' + prior.join('L') + 'L' +
        [...pts].reverse().join('L') + 'Z"/><path d="M' + prior.join('L') + grid + '"/>';
      prior = pts;
    }
    mesh += '<path d="M' + prior.join('L') + '"/></g>';
    const dots = [[244, 9], [217, 35], [221, 66], [188, 103], [196, 131]];
    mesh += '<g class="route"><path stroke-dasharray="3 4" d="M244 9 Q208 23 217 35 T221 66 C221 84 183 86 188 103 S207 121 196 131"/>' +
      dots.map(([x, y]) => '<circle cx="' + x + '" cy="' + y + '" r="3.4"/>').join('') + '</g>';
    $('terrain').innerHTML = mesh;
  }
  landscape();

  const words = {
    intro: ['Papers and blog posts on models that learn during inference.', '追踪测试时训练、快速权重与推理时自适应的论文和博客。'],
    checked: ['Checked ', '上次检查 '], daily: ['Daily at 12:18 UTC+8', '每天 12:18 北京时间'],
    checks: ['Last successful check by source', '各来源最近一次成功检查'], partial: ['Partial scan', '部分来源未更新'],
    all: ['All', '全部'], papers: ['Papers', '论文'], blogs: ['Blogs', '博客'], saved: ['Saved', '收藏'],
    paper: ['Paper', '论文'], blog: ['Blog', '博客'], search: ['Search papers and blogs', '搜索论文和博客'],
    filter: ['Filters', '筛选'], review: ['Review', '收录状态'], area: ['Research area', '研究方向'],
    track: ['Track', '类别'], year: ['Year', '年份'], sort: ['Sort', '排序'], codeOnly: ['With code', '有代码'],
    featured: ['Must-read', '推荐阅读'], reset: ['Reset', '重置'], clear: ['Clear filters', '清除筛选'],
    curated: ['Curated', '精选'], auto: ['Auto-discovered', '自动发现'], core: ['Core TTT', '核心 TTT'],
    foundation: ['Foundations', '基础研究'], related: ['Related memory', '相关记忆机制'],
    newest: ['Newest first', '最新发布'], oldest: ['Oldest first', '最早发布'], az: ['Title A–Z', '标题 A–Z'],
    details: ['Details', '详情'], code: ['Code', '代码'], project: ['Project', '项目'], relatedPaper: ['Related paper', '相关论文'],
    note: ['Auto-discovered entries await review. Saves stay in this browser.', '自动发现的条目尚待审核，收藏仅保存在当前浏览器。'],
    scope: ['Scope', '收录范围'], contribute: ['Contribute', '参与贡献'], curatedFeed: ['Curated RSS', '精选订阅'],
    awaiting: ['Awaiting editorial review', '待人工审核'], save: ['Save', '收藏'], unsave: ['Remove from saved', '取消收藏'],
    empty: ['No matching entries', '暂无匹配条目'], tryAgain: ['Try a different keyword or clear the filters.', '试试其他关键词，或清除筛选条件。'],
    noSaves: ['No saved entries yet', '暂无收藏'], hint: ['Use the bookmark next to a title to save it here.', '点击标题旁的书签图标即可收藏。'],
    browse: ['Browse all', '浏览全部'], more: ['Show more', '加载更多'], remaining: ['remaining', '条剩余'],
    theme: ['Dark mode', '深色模式'], light: ['Light mode', '浅色模式'], results: ['results', '条结果'],
    matched: ['Matched terms', '匹配词'], tags: ['Topics', '主题'], open: ['Open source', '查看原文'],
  };
  const areasZh = ['架构与快速权重', '高效与并行训练', '端到端与原位训练', '理论与分析', '应用', '基础与测试时自适应', '相关神经记忆'];
  function read(key, fallback) {
    try { return JSON.parse(localStorage.getItem('ttt-' + key)) ?? fallback; }
    catch { return fallback; }
  }
  function write(key, value) {
    try { localStorage.setItem('ttt-' + key, JSON.stringify(value)); } catch { /* Session only */ }
  }
  let lang = read('lang', 0) === 1 ? 1 : 0;
  let dark = read('dark', false);
  const saved = new Set(read('saved', []));
  let kind = 'all';
  const pageSize = 15;
  let limit = pageSize;
  const t = key => words[key][lang];
  const icon = id => '<svg aria-hidden="true"><use href="#' + id + '"/></svg>';
  const esc = str => String(str ?? '').replace(/[&<>"']/g, c => ({
    '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
  })[c]);
  function link(url, text, className = '') {
    if (!url || !/^https:\/\//i.test(url)) return '';
    return '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" class="' +
      className + '">' + esc(text) + icon('external') + '</a>';
  }
  function formatDate(value) {
    if (!value) return '—';
    return new Date(value + (value.length === 7 ? '-01' : '') + 'T00:00:00Z')
      .toLocaleDateString(lang ? 'zh-CN' : 'en-US', {year: 'numeric', month: 'short',
        day: value.length === 7 ? undefined : 'numeric', timeZone: 'UTC'});
  }
  const topic = area => lang ? areasZh[data.categories.indexOf(area)] : area;
  function options(id, values, label = t) {
    const select = $(id);
    const old = select.value;
    select.replaceChildren(...values.map(v => new Option(v === 'all' ? t('all') : label(v), v)));
    if (values.includes(old)) select.value = old;
  }
  function setTheme() {
    document.documentElement.classList.toggle('dark', dark);
    $('theme').innerHTML = icon(dark ? 'sun' : 'moon');
    $('theme').setAttribute('aria-label', t(dark ? 'light' : 'theme'));
    document.querySelector('meta[name=theme-color]').content = dark ? '#24231f' : '#faf9f5';
  }
  function translate() {
    document.documentElement.lang = lang ? 'zh-CN' : 'en';
    $('language').textContent = lang ? 'EN' : '中文';
    $('language').lang = lang ? 'en' : 'zh-CN';
    document.querySelectorAll('[data-label]').forEach(el => { el.textContent = t(el.dataset.label); });
    $('search').placeholder = t('search');
    $('search').setAttribute('aria-label', t('search'));
    const dates = Object.values(data.scans);
    const last = dates.filter(Boolean).sort().pop();
    const partial = dates.some(d => !d || d !== last);
    const stale = !last || Date.now() - Date.parse(last + 'T00:00:00+08:00') > 48 * 3600 * 1000;
    $('scan').classList.toggle('partial', partial || stale);
    $('fresh').textContent = partial ? t('partial') : t('checked') + formatDate(last);
    $('checks').innerHTML = Object.entries(data.scans).map(([name, day]) =>
      '<dt>' + esc(name) + '</dt><dd>' + formatDate(day) + '</dd>').join('');
    options('review', ['all', 'curated', 'auto']);
    options('category', ['all', ...data.categories], topic);
    options('track', ['all', 'core', 'foundation', 'related']);
    options('year', ['all', ...new Set(data.items.map(p => p.date.slice(0, 4)))], y => y);
    options('sort', ['newest', 'oldest', 'az']);
    setTheme();
    render();
  }

  function details(p) {
    const badges = [p.curated ? t('curated') : t('awaiting'), p.track && t(p.track),
      p.category && topic(p.category), p.featured && t('featured')].filter(Boolean);
    const tags = p.tags?.length ? '<p>' + t(p.curated ? 'tags' : 'matched') + ' · ' +
      esc(p.tags.join(', ')) + '</p>' : '';
    return '<div class="detail" hidden><p>' + esc(badges.join(' · ')) + '</p>' +
      (p.summary ? '<p class="description">' + esc(p.summary) + '</p>' : '') + tags +
      '<div class="links">' + link(p.url, p.arxiv ? 'arXiv ' + p.arxiv : t('open')) +
      link(p.code, t('code')) + link(p.project, t('project')) + link(p.relatedPaper, t('relatedPaper')) +
      '</div></div>';
  }

  function article(p) {
    const active = saved.has(p.url);
    const label = t(active ? 'unsave' : 'save');
    const title = p.title.replace(/\$\^\{?(\d)\}?\$/g, (_, n) => '⁰¹²³⁴⁵⁶⁷⁸⁹'[n]);
    const byline = [p.authors, p.venue, !p.curated && t('auto')].filter(Boolean).map(esc);
    if (p.code) byline.push(link(p.code, t('code')));
    return '<article><div class="stamp"><time datetime="' + p.date + '">' + formatDate(p.date) +
      '</time><span class="type ' + p.kind + '">' + icon(p.kind) + t(p.kind) + '</span></div>' +
      '<div class="entry"><h2>' + link(p.url, title, 'title') + '</h2><div class="byline">' +
      byline.map(value => '<span>' + value + '</span>').join('') +
      '<button class="expand" aria-expanded="false">' + t('details') + icon('chevron') + '</button></div>' +
      details(p) + '</div><button class="bookmark" title="' + label + '" aria-label="' + label + ' ' +
      esc(title) + '" aria-pressed="' + active + '" data-url="' + esc(p.url) + '">' + icon('mark') + '</button></article>';
  }

  const inKind = (p, view) => view === 'all' || p.kind === view || (view === 'saved' && saved.has(p.url));
  const fields = ['review', 'category', 'track', 'year', 'sort'];
  const normalize = value => value.toLowerCase().replace(/[\s‐‑–—-]+/g, ' ').trim();
  const searchText = new Map(data.items.map(p => [p, normalize([p.title, p.authors, p.summary, p.venue,
    p.category, p.arxiv, p.tags?.join(' ')].join(' '))]));
  function render() {
    const [review, category, track, year, sort] = fields.map(id => $(id).value);
    const query = normalize($('search').value);
    const code = $('code').checked, featured = $('featured').checked;
    const n = fields.filter(id => $(id).selectedIndex > 0).length + Number(code) + Number(featured);
    $('filter-count').textContent = n || '';
    const filtered = data.items.filter(p =>
      (review === 'all' || p.curated === (review === 'curated')) &&
      (category === 'all' || p.category === category) && (track === 'all' || p.track === track) &&
      (year === 'all' || p.date.startsWith(year)) && (!code || p.code) && (!featured || p.featured) &&
      (!query || searchText.get(p).includes(query)));
    document.querySelectorAll('[data-kind]').forEach(btn => {
      const view = btn.dataset.kind;
      btn.setAttribute('aria-pressed', view === kind);
      btn.querySelector('small').textContent = filtered.filter(p => inKind(p, view)).length;
    });
    const rows = filtered.filter(p => inKind(p, kind));
    if (sort === 'oldest') rows.sort((a,b) => a.date.localeCompare(b.date));
    if (sort === 'az') rows.sort((a,b) => a.title.localeCompare(b.title));
    $('list').innerHTML = rows.slice(0, limit).map(article).join('');
    $('count').textContent = rows.length + ' ' + t('results');
    $('empty').hidden = rows.length !== 0;
    const noSaves = kind === 'saved' && !query && !n;
    $('empty').querySelector('h2').textContent = t(noSaves ? 'noSaves' : 'empty');
    $('empty').querySelector('p').textContent = t(noSaves ? 'hint' : 'tryAgain');
    $('empty').querySelector('button').textContent = t(noSaves ? 'browse' : 'clear');
    $('more').hidden = rows.length <= limit;
    $('more').textContent = t('more') + ' · ' + Math.max(0, rows.length - limit) + ' ' + t('remaining');
  }
  function refresh() { limit = pageSize; render(); }
  $('list').addEventListener('click', e => {
    const btn = e.target.closest('button');
    if (!btn) return;
    if (btn.classList.contains('expand')) {
      const detail = btn.closest('article').querySelector('.detail');
      detail.hidden = !detail.hidden;
      btn.setAttribute('aria-expanded', !detail.hidden);
    } else {
      const url = btn.dataset.url;
      if (saved.has(url)) saved.delete(url);
      else saved.add(url);
      write('saved', [...saved]);
      if (kind === 'saved') return render();
      const label = t(saved.has(url) ? 'unsave' : 'save');
      btn.setAttribute('aria-pressed', saved.has(url));
      btn.title = label;
      btn.setAttribute('aria-label', label + ' ' + btn.closest('article').querySelector('.title').textContent);
      const count = document.querySelector('[data-kind=saved] small');
      count.textContent = Number(count.textContent) + (saved.has(url) ? 1 : -1);
    }
  });
  $('tabs').addEventListener('click', e => {
    const view = e.target.closest('button')?.dataset.kind;
    if (view) { kind = view; refresh(); }
  });
  $('more').onclick = () => {
    const start = limit;
    limit += pageSize;
    render();
    $('list').children[start]?.querySelector('.title').focus({preventScroll:true});
  };
  $('language').onclick = () => { lang = 1 - lang; write('lang', lang); translate(); };
  $('theme').onclick = () => { dark = !dark; write('dark', dark); setTheme(); };
  $('toggle').onclick = () => {
    $('filters').hidden = !$('filters').hidden;
    $('toggle').setAttribute('aria-expanded', !$('filters').hidden);
  };
  $('filters').onreset = () => { $('search').value = ''; queueMicrotask(refresh); };
  $('empty').querySelector('button').onclick = () => { kind = 'all'; $('filters').reset(); };
  $('filters').onchange = $('search').oninput = refresh;
  document.addEventListener('click', e => { if (!e.target.closest('#scan')) $('scan').open = false; });
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) {
      e.preventDefault(); $('search').focus();
    }
    if (e.key === 'Escape') {
      $('scan').open = false;
      if (document.activeElement === $('search')) $('search').blur();
      else if (!$('filters').hidden) $('toggle').click();
    }
  });
  translate();
})();
