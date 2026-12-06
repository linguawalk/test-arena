const sections = {
  vocabulary: ['문자·어휘', {
    kanji: ['한자 읽기', '문장 속 한자의 읽는 법을 고르세요.', '54321'],
    writing: ['한자 표기', '히라가나의 발음과 문장 속 의미에 맞는 표기를 고르세요.', '5432'],
    formation: ['단어 형성', '앞뒤에 붙어 의미를 완성하는 요소를 찾으세요.', '2'],
    context: ['문맥에 맞는 어휘', '빈칸 앞뒤의 의미와 자연스러운 결합을 확인하세요.', '54321'],
    paraphrase: ['유의 표현', '밑줄 친 말이 문장 안에서 전달하는 의미를 다른 표현으로 찾아보세요.', '54321'],
    usage: ['어휘 용법', '의미뿐 아니라 함께 쓰는 조사, 목적어, 상황도 확인하세요.', '4321'],
  }],
  grammar: ['문법', {
    form: ['문법 형식 선택', '빈칸 앞뒤의 형태를 살피고 문장 전체의 의미에 맞는 표현을 고르세요.', '54321'],
    order: ['문장 배열', '어구를 모두 한 번씩 사용해 문장을 완성한 뒤 ★ 자리에 오는 어구를 고르세요.', '54321'],
    text: ['글의 문법', '앞뒤 문장의 관계가 대조, 결과, 보충 중 무엇인지 생각해 보세요.', '54321'],
  }],
  reading: ['독해', {
    short: ['단문 이해', '질문이 요구하는 조건을 먼저 확인하고 근거 표현을 찾으세요.', '54321'],
    medium: ['중문 이해', '문단별 요점을 잡고 이유나 판단을 뒷받침하는 문장을 찾으세요.', '54321'],
    long: ['장문 이해', '사례와 결론의 관계를 중심으로 글의 흐름을 따라가세요.', '31'],
    compare: ['통합 이해', '두 글의 주장이나 제안을 비교해 공통점과 차이점을 구분하세요.', '21'],
    theme: ['장문의 주장 이해', '예시의 세부사항과 필자가 전달하려는 중심 주장을 구분하세요.', '21'],
    search: ['정보 검색', '시간, 이용 조건, 비용을 하나씩 대조하세요.', '54321'],
  }],
  listening: ['청해', {
    task: ['과제 이해', '누가 무엇을 해야 하는지, 행동의 순서가 바뀌는지 들으세요.', '54321'],
    point: ['포인트 이해', '질문이 요구하는 수치, 조건이나 이유를 집중해서 들으세요.', '54321'],
    'summary-listen': ['개요 이해', '개별 사례보다 화자가 마지막에 강조하는 내용을 들어보세요.', '321'],
    utterance: ['발화 표현', '상황과 의도에 맞게 말하려면 어떤 표현이 자연스러운지 들어보세요.', '543'],
    quick: ['즉시 응답', '질문이나 부탁의 의도를 듣고 대화가 자연스럽게 이어지는 응답을 고르세요.', '54321'],
    integrated: ['통합 이해', '여러 선택지의 조건을 들으면서 필요한 조건을 모두 만족하는 답을 찾으세요.', '21'],
  }],
};

const levels = {
  N5: '기초 문장과 친숙한 일상 표현',
  N4: '기본 문법과 일상생활의 글·대화',
  N3: '일상생활의 다소 복잡한 글과 대화',
  N2: '다양한 상황에서 쓰이는 글과 대화',
  N1: '복잡한 논지와 함축적 표현',
};
const main = document.querySelector('#content');
const gradeNav = document.querySelector('#levels');
const typeNav = document.querySelector('#types');
const menu = document.querySelector('#menu');
const mobile = matchMedia('(max-width: 760px)');
const pageSize = 10;
const loaded = new Map();
const format = count => count.toLocaleString('ko-KR');
let playback;
let renderVersion = 0;

function el(tag, text, attrs = {}) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  for (const [name, value] of Object.entries(attrs)) element.setAttribute(name, value);
  return element;
}

const a = (text, hash) => el('a', text, { href: '#' + hash });
const btn = (text, primary = false) => el('button', text, { type: 'button', class: primary ? 'primary' : '' });
const jp = text => el('p', text, { lang: 'ja', class: 'japanese' });

function disclosure(label, child) {
  const panel = el('details');
  panel.append(el('summary', label), child);
  return panel;
}

async function getJSON(path) {
  const response = await fetch('/jlpt/' + path);
  if (!response.ok) throw new Error('JLPT practice unavailable');
  return response.json();
}

function stopAudio() {
  if (!playback) return;
  playback.status.textContent = '';
  playback = undefined;
  window.speechSynthesis?.cancel();
}

function audio(text, options = []) {
  const actions = el('div', undefined, { class: 'actions' });
  const play = btn('음성 재생', true), stop = btn('정지'), status = el('p', undefined, { role: 'status', class: 'status' });
  actions.append(play, stop, status);
  play.onclick = () => {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) {
      status.textContent = '이 브라우저는 음성 재생을 지원하지 않습니다.';
      return;
    }
    stopAudio();
    const voices = speechSynthesis.getVoices().filter(voice => /^ja(?:-|_)/i.test(voice.lang));
    const lines = [...text.split('／'), ...options.map((option, i) => (i + 1) + '番。' + option)];
    const queue = lines.map((line, index) => {
      const utterance = new SpeechSynthesisUtterance(line.replace(/^[男女]：/, ''));
      utterance.lang = 'ja-JP';
      utterance.rate = 0.92;
      utterance.voice = voices[index % 2] ?? voices[0] ?? null;
      return utterance;
    });
    const playing = { queue, status };
    playback = playing;
    status.textContent = '재생 중입니다.';
    function next(index) {
      if (playback !== playing) return;
      if (index === queue.length) {
        playback = undefined;
        status.textContent = '재생 완료';
        return;
      }
      const utterance = queue[index];
      utterance.onend = () => next(index + 1);
      utterance.onerror = () => {
        if (playback !== playing) return;
        stopAudio();
        status.textContent = '일본어 음성을 재생할 수 없습니다. 기기의 일본어 음성 설정을 확인해 주세요.';
      };
      speechSynthesis.speak(utterance);
    }
    next(0);
  };
  stop.onclick = stopAudio;
  return actions;
}

function exercise(item, index, type, isListening) {
  const panel = el('section', undefined, { class: 'exercise' });
  panel.append(el('h2', '문제 ' + (index + 1)));
  if (isListening) {
    const spokenChoices = type === 'quick' || type === 'utterance';
    panel.append(audio(item.source ?? item.prompt, spokenChoices ? item.options : []));
  } else if (item.source) panel.append(jp(item.source));
  const field = el('fieldset', undefined, { lang: 'ja' });
  field.append(el('legend', item.prompt));
  for (const [i, option] of item.options.entries()) {
    const label = el('label', undefined, { class: 'choice' });
    label.append(el('input', undefined, { type: 'radio', name: 'answer-' + index, value: option }),
      el('span', (i + 1) + '. ' + option));
    field.append(label);
  }
  const score = el('p', undefined, { role: 'status', class: 'status' });
  const check = btn('정답 확인', true);
  check.onclick = () => {
    const choice = field.querySelector('input:checked');
    score.textContent = choice ? (choice.value === item.answer ? '정답입니다.' : '오답입니다. 아래 해설에서 근거를 확인하세요.') : '보기를 하나 선택해 주세요.';
  };
  field.onchange = () => { score.textContent = ''; };
  const explanation = el('p');
  explanation.append(el('strong', '정답 '), el('span', item.answer, { lang: 'ja' }), document.createTextNode(' · ' + item.note));
  panel.append(field, check, score, disclosure('정답과 해설', explanation));
  if (isListening && item.source) panel.append(disclosure('음성 스크립트', jp(item.source.replaceAll('／', '\n'))));
  return panel;
}

function pagination(route, page, totalPages, position) {
  const nav = el('nav', undefined, { class: 'pages', 'aria-label': position + ' 문제 페이지 이동' });
  if (page > 1) nav.append(a('이전', route + '/' + (page - 1)));
  const select = el('select', undefined, { 'aria-label': '문제 페이지' });
  for (let i = 1; i <= totalPages; i++) select.append(el('option', i + ' / ' + totalPages + '쪽', { value: i }));
  select.value = page;
  select.onchange = () => { location.hash = route + '/' + select.value; };
  nav.append(select);
  if (page < totalPages) nav.append(a('다음', route + '/' + (page + 1)));
  return nav;
}

async function render(counts) {
  if (location.hash === '#content') return;
  const stamp = ++renderVersion;
  const [requested, selected, requestedPage] = location.hash.slice(1).split('/');
  const grade = Object.hasOwn(levels, requested) ? requested : 'N5';
  const gradeCounts = counts[grade];
  stopAudio();
  main.replaceChildren();
  gradeNav.replaceChildren();
  typeNav.replaceChildren();
  for (const key of Object.keys(levels)) {
    const tab = a(key, key);
    if (grade === key) tab.setAttribute('aria-current', 'page');
    gradeNav.append(tab);
  }
  let topic;
  for (const [key, [title, types]] of Object.entries(sections)) {
    const heading = el('p');
    const sectionLink = a(title, grade + '/' + key);
    if (key === selected) sectionLink.setAttribute('aria-current', 'page');
    heading.append(sectionLink);
    typeNav.append(heading);
    for (const [type, [label, tip, grades]] of Object.entries(types)) {
      if (!grades.includes(grade[1])) continue;
      const anchor = a(label, grade + '/' + type);
      if (type === selected) {
        anchor.setAttribute('aria-current', 'page');
        topic = { label, tip, listening: key === 'listening', count: gradeCounts[type] };
      }
      typeNav.append(anchor);
    }
  }
  if (mobile.matches) menu.open = false;
  if (topic?.count) {
    const route = grade + '/' + selected;
    const pages = Math.ceil(topic.count / pageSize);
    const page = /^\d+$/.test(requestedPage) ? Math.max(1, Math.min(pages, Number(requestedPage))) : 1;
    const first = (page - 1) * pageSize;
    const body = el('div');
    body.append(el('p', '문항을 불러오는 중입니다.', { role: 'status' }));
    main.append(el('h1', grade + ' ' + topic.label), el('p', topic.tip, { class: 'tip' }),
      el('p', '총 ' + format(topic.count) + '문항 · 문제 ' + (first + 1) + '–' + Math.min(first + pageSize, topic.count)),
      pagination(route, page, pages, '상단'), body, pagination(route, page, pages, '하단'));
    try {
      if (!loaded.has(route)) loaded.set(route, getJSON('practice/' + grade + '-' + selected + '.json'));
      const questions = await loaded.get(route);
      if (stamp !== renderVersion) return;
      body.replaceChildren(...questions.slice(first, first + pageSize)
        .map((item, index) => exercise(item, first + index, selected, topic.listening)));
    } catch {
      loaded.delete(route);
      if (stamp !== renderVersion) return;
      body.replaceChildren(el('p', '문항을 불러오지 못했습니다. 페이지를 새로고침해 주세요.', { role: 'status' }));
    }
  } else {
    const area = Object.hasOwn(sections, selected) ? selected : '';
    const shownTypes = area ? Object.keys(sections[area][1]) : Object.keys(gradeCounts);
    const shownCount = shownTypes.reduce((sum, type) => sum + (gradeCounts[type] ?? 0), 0);
    main.append(el('h1', 'JLPT ' + grade + (area ? ' ' + sections[area][0] : ' 연습')),
      el('p', levels[grade] + ' · ' + format(shownCount) + '문항. 풀어볼 출제 유형을 선택하세요.'));
    for (const [key, [title, types]] of Object.entries(sections)) {
      if (area && key !== area) continue;
      main.append(el('h2', title));
      const list = el('ul', undefined, { class: 'type-list' });
      for (const [type, [label, , grades]] of Object.entries(types)) {
        if (!grades.includes(grade[1])) continue;
        const count = gradeCounts[type] ?? 0;
        const li = el('li');
        li.append(a(label, grade + '/' + type), el('span', format(count) + '문항'));
        list.append(li);
      }
      main.append(list);
    }
    if (!area) main.append(el('p', '같은 주제나 표현을 다른 문맥과 유형으로 다시 연습할 수 있습니다. 청해는 브라우저의 일본어 음성으로 재생합니다.'),
      el('a', 'JLPT 공식 출제 구성', { href: 'https://www.jlpt.jp/guideline/testsections.html' }));
  }
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

try {
  const counts = await getJSON('counts.json');
  mobile.addEventListener('change', ({ matches }) => { menu.open = !matches; });
  addEventListener('hashchange', () => render(counts));
  render(counts);
} catch {
  main.replaceChildren(el('p', '문제를 불러오지 못했습니다. 새로고침해 주세요.', { role: 'status' }));
}
