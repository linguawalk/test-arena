for (const form of document.querySelectorAll('[data-comprehension]')) {
  form.addEventListener('submit', event => {
    event.preventDefault();
    const answers = [...form.querySelectorAll('[data-correct]')];
    const selections = new FormData(form);
    const correct = answers.filter((answer, index) =>
      selections.get(`q${index + 1}`) === answer.dataset.correct).length;
    form.querySelector('[role="status"]').textContent =
      `정답 ${correct}/${answers.length}문항 · 미응답 ${answers.length - [...selections.keys()].length}문항`;
    form.querySelector(':scope > details').open = true;
  });
}

for (const draft of document.querySelectorAll('[data-draft]')) {
  const status = draft.closest('label').nextElementSibling;
  draft.addEventListener('input', () => {
    const count = draft.value.trim().match(/\S+/gu)?.length ?? 0;
    status.textContent = `${count} palabras`;
  });
}

// 회차 분리: 같은 유형의 연습을 최대 12회로 나누어 한 회씩 보여 줍니다.
(() => {
  const main = document.querySelector('#learning-content');
  const exercises = main ? [...main.querySelectorAll(':scope > article.exercise')] : [];
  if (exercises.length < 2) return;
  const sessions = Math.min(12, exercises.length);
  const size = Math.ceil(exercises.length / sessions);
  const groups = Array.from({ length: Math.ceil(exercises.length / size) }, (_, i) => exercises.slice(i * size, (i + 1) * size));
  const countOf = list => list.reduce((sum, el) => sum + (el.querySelectorAll('[data-correct]').length || el.querySelectorAll('h4').length || 1), 0);
  const unit = exercises[0].querySelector('[data-correct], h4') ? '문항' : '과제';
  const info = document.createElement('p');
  const bars = ['상단', '하단'].map(position => {
    const nav = document.createElement('nav');
    nav.className = 'pages';
    nav.setAttribute('aria-label', `${position} 회차 이동`);
    return nav;
  });
  exercises[0].before(info, bars[0]);
  exercises.at(-1).after(bars[1]);
  function show(number) {
    const current = Math.max(1, Math.min(groups.length, number));
    exercises.forEach(el => { el.hidden = true; });
    groups[current - 1].forEach(el => { el.hidden = false; });
    const before = groups.slice(0, current - 1).reduce((sum, list) => sum + countOf(list), 0);
    info.textContent = `${current}회 · ${before + 1}${countOf(groups[current - 1]) > 1 ? '–' + (before + countOf(groups[current - 1])) : ''}${unit} (전체 ${countOf(exercises)}${unit}, ${groups.length}회)`;
    bars.forEach(nav => {
      const select = document.createElement('select');
      select.setAttribute('aria-label', '회차 선택');
      groups.forEach((_, i) => select.append(new Option(`${i + 1}회 / ${groups.length}회`, i + 1, false, i + 1 === current)));
      select.addEventListener('change', () => { location.hash = select.value; });
      const items = [select];
      if (current > 1) items.unshift(Object.assign(document.createElement('a'), { href: `#${current - 1}`, textContent: '이전 ' }));
      if (current < groups.length) items.push(Object.assign(document.createElement('a'), { href: `#${current + 1}`, textContent: ' 다음' }));
      nav.replaceChildren(...items);
    });
  }
  const read = () => show(Number(location.hash.slice(1)) || 1);
  window.addEventListener('hashchange', () => { read(); main.scrollIntoView(); });
  read();
})();
