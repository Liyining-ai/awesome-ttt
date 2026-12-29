'use strict';

const TTTSearch = (() => {
  function normalize(value) {
    return value.normalize('NFKC').toLowerCase()
      .replace(/\\text\{([^{}]+)\}/g, '$1')
      .replace(/\$?\^\{?([0-9]+)\}?\$?/g, '$1')
      .replace(/[\s$‐‑–—-]+/g, ' ').trim();
  }

  function title(p) {
    const text = p.title.replace(/\$?\^(?:\\text)?\{?([0-9]+)\}?\$?/g, (_, digits) =>
      digits.replace(/\d/g, n => '⁰¹²³⁴⁵⁶⁷⁸⁹'[n]));
    return p.model ? p.model + ' · ' + text : text;
  }

  function index(p) {
    return normalize([p.title, p.model, ...(p.aliases || []), p.authors, p.summary, p.venue,
      p.category, p.arxiv, ...(p.tags || [])].join(' '));
  }

  function matcher(input) {
    const query = normalize(input);
    // Require a complete model token so T5 doesn't also match ET5 or ViT5.
    if (/^[a-z]+\d+$/.test(query)) {
      const model = new RegExp('\\b' + query + '\\b');
      return text => model.test(text);
    }
    return text => text.includes(query);
  }

  return {index, matcher, title};
})();

if (typeof module !== 'undefined') module.exports = TTTSearch;
