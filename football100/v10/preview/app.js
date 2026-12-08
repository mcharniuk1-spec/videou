'use strict';

const data = window.aboutFootballPreview;
const main = document.querySelector('#main');
const route = new URLSearchParams(location.search);
const escapeText = (value) => String(value ?? '').replace(/[&<>"']/g,
  (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
const storyLink = (id, archive = false) => `index.html?${archive ? 'legacy' : 'story'}=${encodeURIComponent(id)}`;
const publicLink = (url, label) => /^https:\/\//.test(url || '')
  ? `<a href="${escapeText(url)}" target="_blank" rel="noopener noreferrer">${escapeText(label)}</a>` : '';

function renderProof(id) {
  const proof = data.style[id];
  const thumbnail = proof.poster || proof.photo;
  const alt = proof.poster ? `Постер ${proof.style} зі справжнім архівним фото` : `Архівне фото для ${proof.style}`;
  return `<a class="proof ${proof.poster ? '' : 'photo'}" href="${storyLink(id)}"><figure>
    <img src="${escapeText(thumbnail)}" alt="${escapeText(alt)}" width="270" height="390">
    <figcaption><b lang="en">${escapeText(proof.style)}</b><small>${escapeText(id)}</small></figcaption>
  </figure></a>`;
}

function renderTile(story) {
  return `<a class="tile" href="${storyLink(story.id)}">
    <div class="meta"><span class="rank">${escapeText(story.id)}</span><small>${escapeText(story.status)}</small></div>
    <h3 lang="en">${escapeText(story.title)}</h3>
    <small>${escapeText(story.subject)} · ${escapeText(story.style)}</small>
  </a>`;
}

function renderRelease(release) {
  if (!release) return '';
  return `<p><a href="${escapeText(release.captions)}" download>Завантажити субтитри SRT</a></p>
    <details class="release-copy"><summary>Заголовок і опис для YouTube</summary>
      <p lang="en"><strong>${escapeText(release.title)}</strong></p>
      <p class="description" lang="en">${escapeText(release.description)}</p>
    </details>`;
}

function renderHome() {
  const published = data.progress.reduce((count, group) => count + group.entries.length, 0);
  const total = data.progress.reduce((count, group) => count + group.total, 0);
  const ready = data.progress.reduce((count, group) => count + group.ready.length, 0);
  const proofs = Object.keys(data.style).reverse();
  const newestReels = data.upcoming.filter((story) => story.release_style && data.style[story.id]?.poster)
    .sort((a, b) => b.release_modified_at - a.release_modified_at).map((story) => story.id);
  main.innerHTML = `<section class="intro" aria-labelledby="page-title">
    <div><h1 id="page-title">Прев’ю<br>випусків</h1>
      <p>Фінальні відео, обкладинки, субтитри й стан публікації.</p>
      <div class="counts"><div class="count"><b>${published}</b><span>опубліковано</span></div>
        <div class="count"><b>${ready}</b><span>готові до публікації</span></div>
        <div class="count"><b>${total - published - ready}</b><span>ще в роботі</span></div></div>
      </div>
      <div class="styles" aria-label="Прев’ю постерів">${(newestReels.length ? newestReels : proofs).slice(0, 3).map(renderProof).join('')}</div>
    </section>
    <section class="section" aria-labelledby="publication-title">
      <h2 id="publication-title">${published} із ${total} опубліковано</h2>
      <ul>${data.progress.map((group) => `<li><strong>${group.entries.length} із ${group.total}</strong> ${escapeText(group.label)}
        · ${group.ready.length} готові до публікації
        ${group.entries.length ? `<ul>${group.entries.map((entry) =>
          `<li>${publicLink(entry.url, `${entry.number} · ${entry.topic}`)}
          ${group.show_style ? ` · ${escapeText(entry.style)}` : ''}</li>`).join('')}</ul>` : ''}</li>`).join('')}</ul>
    </section>
    <section class="section" aria-labelledby="stories-title">
      <div class="bar"><div><h2 id="stories-title">Добірка сюжетів</h2><p class="sub" id="results" aria-live="polite"></p></div>
        <div class="controls"><input type="search" id="search" placeholder="Пошук за сюжетом" aria-label="Пошук за сюжетом">
        <select id="filter" aria-label="Партія сюжетів"><option value="all">Усі сюжети</option><option value="ready">Готові до публікації</option><option value="editorial">З оцінкою</option>
        <option value="legacy">20 попередніх</option><option value="fresh">80 нових зачіпок</option></select></div></div>
      <div class="grid" id="stories"></div></section>`;
  const search = main.querySelector('#search');
  const filter = main.querySelector('#filter');
  const list = main.querySelector('#stories');
  function update() {
    const query = search.value.trim().toLocaleLowerCase();
    const filtered = data.upcoming.filter((story) => {
      const category = { all: true, ready: Boolean(story.release && !story.public_short), editorial: story.kind === 'editorial',
        legacy: story.batch === 'Попередня', fresh: story.batch === 'Нова' };
      return category[filter.value] && `${story.id} ${story.title} ${story.subject}`.toLocaleLowerCase().includes(query);
    });
    main.querySelector('#results').textContent = `Показано ${filtered.length} зі ${data.upcoming.length}`;
    list.innerHTML = filtered.length ? filtered.map(renderTile).join('') : '<p class="panel">Нічого не знайдено.</p>';
  }
  search.addEventListener('input', update);
  filter.addEventListener('change', update);
  if (route.get('view') === 'ready') filter.value = 'ready';
  update();
}

function renderStory(id) {
  const story = data.upcoming.find((entry) => entry.id === id);
  if (!story) return renderMissing();
  document.title = `${story.title} · About Football`;
  const proof = data.style[id];
  const aside = proof ? `<figure><img src="${escapeText(proof.poster || proof.photo)}" alt="${escapeText(proof.style)} · архівні фото"
    width="370" height="658"><figcaption>${escapeText(proof.style)}${proof.credit ? ` · ${escapeText(proof.credit)}` : ''}<br>
    <a href="${escapeText(proof.source_notes)}">Оригінали, дати й ліцензії</a></figcaption></figure>`
    : '<aside class="panel"><h2>Постер і відео</h2><p>Постер ще готується. Стан реальних матеріалів вказано нижче під джерелами.</p></aside>';
  const links = [publicLink(story.primary, 'Основне джерело'), publicLink(story.secondary, 'Друге джерело'),
    publicLink(story.rights_url, 'Фото або матеріал для перевірки прав'),
    publicLink(story.short_demand_url, 'Short для перевірки попиту')].filter(Boolean).map((link) => `<li>${link}</li>`).join('');
  main.innerHTML = `<article class="detail"><div><a class="back" href="index.html">До добірки</a>
    <div class="meta">${escapeText(id)} · ${escapeText(story.status)}${story.rank ? ` · ${story.total}/100` : ''}</div>
    <h1 lang="en">${escapeText(story.title)}</h1><p>${escapeText(story.subject)} · ${escapeText(story.date)}</p>
    ${story.public_short ? `<p>${publicLink(story.public_short, 'Опублікований Short на YouTube')}</p>` : ''}
    <h2>Кут сюжету</h2><p lang="en">${escapeText(story.angle)}</p>
    ${story.treatment ? `<h2>Перші дві секунди</h2><p lang="en">${escapeText(story.treatment[0])}</p>
      <p>${escapeText(story.treatment[1])}</p><p><a href="../editorial/TREATMENTS.md">Повний редакційний розбір</a> ·
      <a href="../editorial/DEMAND.md">Попит на точну подію</a></p>` : ''}
    ${story.demand_evidence ? `<h2>Попит</h2><p>${escapeText(story.demand_evidence)}</p>` : ''}
    ${story.review ? `<h2>${escapeText(story.review.label)}</h2>
      <video src="${escapeText(story.review.path)}"${story.review.poster ? ` poster="${escapeText(story.review.poster)}"` : ''}
        controls playsinline preload="metadata"></video>
      ${story.review.awaits_match_footage ? '<p>Підписані архівні матеріали й анімація. Дозволені кадри з матчу ще потрібні для випуску.</p>' : ''}
      ${story.review.qa ? `<p><a href="${escapeText(story.review.qa)}">Перевірка монтажу</a></p>` : ''}` : ''}
    ${renderRelease(story.release)}
    <h2>Джерела</h2><ul>${links}</ul>
    <h2>Матеріали</h2><p>${escapeText(story.rights)}</p><p lang="en">${escapeText(story.note)}</p>
    </div>${aside}</article>`;
}

const edits = {
  '028': { title: 'Ronaldo Nazário · the 2002 haircut', reason: 'Опублікований перемонтаж із відновленими позначками джерел.' },
  '059': { title: 'Fleetwood Town · cup upset', reason: 'Новий монтаж відтворює серію пенальті. Для обкладинки потрібні підтверджені портрети Лінча й Хогі.' },
  '010': { title: 'Benzema · Formula One and the Saudi debut', reason: 'Опублікований перемонтаж із хвилинами дебютного хет-трику та датованим контекстом угоди.' },
  '091': { title: 'The winger who let his followers vote', reason: 'За протоколом матч завершився 6–1. Нова озвучка виправляє рахунок. Для повного монтажу потрібні підтверджені кадри гравця.' },
};

function renderArchive(editOnly) {
  main.innerHTML = `<section class="section"><h1>${editOnly ? 'Стара черга' : 'Попередні 100'}</h1>
    <p class="sub">${editOnly ? 'Перемонтажі, замінені сюжети й підтверджені публікації.' : 'До нових перемонтажів 49 випусків охоплювали 33 сюжети. 67 сюжетів ще не виходили.'}</p>
    <div class="archive-list">${data.archive.filter((story) => !editOnly || edits[story.id]).map((story) =>
      `<a class="archive-row" href="${storyLink(story.id, true)}"><span>${escapeText(story.id)}</span>
        <span lang="en">${escapeText((editOnly && story.replacement?.title) || edits[story.id]?.title || story.title)}</span>
        <small>${editOnly && story.public_short ? 'Опубліковано · Public' :
          editOnly && story.replacement ? escapeText(story.replacement.status) :
          story.editions ? `Випусків: ${story.editions}` : 'Не опубліковано'}</small></a>`).join('')}</div></section>`;
}

function renderLegacy(id) {
  const story = data.archive.find((entry) => entry.id === id);
  if (!story) return renderMissing();
  const edit = edits[id];
  const replacement = story.replacement;
  const review = replacement || story.review;
  const asOf = review?.path ?? `../../v9/art/exports/upload_full/${id}.mp4`;
  const media = review?.media === 'audio'
    ? `<audio src="${escapeText(asOf)}" controls preload="metadata"></audio>`
    : `<video src="${escapeText(asOf)}"${review?.poster ? ` poster="${escapeText(review.poster)}"` : ''}
      controls playsinline preload="metadata"></video>`;
  const aside = edit ? `<figure>${media}
    <figcaption>${escapeText(review?.label || 'Перемонтаж V9 · локальна копія')}
    ${review?.qa ? `<br><a href="${escapeText(review.qa)}">Перевірка монтажу</a>` : ''}</figcaption></figure>` : '';
  const links = story.links.map((url, i) => `<li>${publicLink(url, `Публічне видання ${i + 1}`)}</li>`).join('');
  const candidate = data.upcoming.find((entry) => entry.id === id);
  main.innerHTML = `<article class="detail"><div><a class="back" href="index.html?view=${edit ? 'edits' : 'archive'}">До архіву</a>
    <div class="meta">${escapeText(id)} · ${edit && story.public_short ? 'Опубліковано · Public' :
      replacement ? escapeText(replacement.status) : story.editions ? `Публічних видань: ${story.editions}` : 'Не опубліковано'}</div>
    <h1 lang="en">${escapeText(replacement?.title || edit?.title || story.title)}</h1>
    ${replacement ? `<p>${escapeText(replacement.topic)}</p><p>Попередній сюжет · ${escapeText(edit.title)}</p>` :
      edit ? `<p>${escapeText(edit.reason)}</p>` : ''}
    ${story.public_short ? `<p>${publicLink(story.public_short, 'Опублікований Short на YouTube')}</p>` : ''}
    ${links ? `<h2>Раніші випуски YouTube</h2><ul>${links}</ul>` : ''}
    ${candidate ? `<p><a href="${storyLink(id)}">Кандидат на новий монтаж</a></p>` : ''}
    ${renderRelease(story.release)}
    <h2>Попередній відеофайл</h2><p lang="en">${escapeText(story.export || 'Unavailable')}</p>
    </div>${aside}</article>`;
}

function renderMissing() {
  main.innerHTML = '<section class="section"><h1>Сюжет не знайдено</h1><p class="sub"><a href="index.html">До добірки</a></p></section>';
}

const view = route.get('view');
const story = route.get('story');
const legacy = route.get('legacy');
const active = story ? 'index.html' : legacy ? (edits[legacy] ? 'index.html?view=edits' : 'index.html?view=archive')
  : ['archive', 'edits'].includes(view) ? `index.html?view=${view}` : 'index.html';
document.querySelector(`nav a[href="${active}"]`)?.setAttribute('aria-current', 'page');
if (story) renderStory(story);
else if (legacy) renderLegacy(legacy);
else if (view === 'archive' || view === 'edits') renderArchive(view === 'edits');
else renderHome();
