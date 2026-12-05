const menu = document.querySelector('#types');
const content = document.querySelector('#content');
const compact = matchMedia('(max-width: 760px)');
const menuPanel = document.querySelector('#menu');
if (compact.matches) menuPanel.open = false;
compact.addEventListener('change', ({ matches }) => { menuPanel.open = !matches; });

const sections = new Map();
const topics = new Map();
const pageSize = 8;
const formatCount = number => number.toLocaleString('ko-KR');
const itemCount = task => task.questions?.length ?? task.answers?.length ?? 1;
let recorder;
let recordingURL;
let activeSpeech = [];

function element(tag, text, attributes = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  return node;
}

function link(text, href) {
  return element('a', text, { href: '#' + href });
}

function button(text, primary = false) {
  return element('button', text, { type: 'button', class: primary ? 'primary' : '' });
}

function details(label, ...children) {
  const panel = element('details');
  panel.append(element('summary', label), ...children);
  return panel;
}

function status() {
  return element('p', undefined, { class: 'status', role: 'status' });
}

function paragraph(text, source = false) {
  return element('p', text, source ? { class: 'source-text', lang: 'en' } : {});
}

function objective(group, task) {
  const inputs = [];
  const explanations = [];
  for (const [i, question] of task.questions.entries()) {
    const field = element('fieldset');
    field.append(element('legend', question.prompt, { lang: 'en' }));
    inputs.push(field);
    const name = task.id + '-' + i;
    question.options.forEach((option, index) => {
      const label = element('label', undefined, { class: 'choice' });
      label.append(element('input', undefined, { type: 'radio', name, value: index }),
                   element('span', option, { lang: 'en' }));
      field.append(label);
    });
    explanations.push(paragraph((i + 1) + '. ' + question.options[question.key] + ' — ' + question.note));
    group.append(field);
  }
  const check = button('채점하기', true);
  const result = status();
  check.addEventListener('click', () => {
    const choices = inputs.map(field => field.querySelector('input:checked'));
    if (choices.some(choice => !choice)) {
      result.textContent = '각 질문의 보기를 하나씩 선택하세요.';
      return;
    }
    const score = choices.filter((choice, i) => Number(choice.value) === task.questions[i].key).length;
    result.textContent = choices.length + '문항 중 ' + score + '문항 정답입니다.';
  });
  group.addEventListener('change', () => { result.textContent = ''; });
  group.append(check, result, details('정답과 해설', ...explanations));
}

function missingWords(group, task) {
  const passage = paragraph(undefined, true);
  const inputs = [];
  const pieces = task.text.split(/\[\[(\d+)\]\]/);
  pieces.forEach((text, i) => {
    if (i % 2 === 0) {
      passage.append(text);
    } else {
      const index = Number(text);
      const input = element('input', undefined, {
        type: 'text', 'aria-label': (index + 1) + '번 빠진 글자', autocomplete: 'off', spellcheck: 'false',
        maxlength: task.answers[index].length + 3
      });
      inputs[index] = input;
      passage.append(input);
    }
  });
  const result = status();
  const check = button('채점하기', true);
  check.addEventListener('click', () => {
    const n = inputs.filter((input, i) => input.value.trim().toLowerCase() === task.answers[i]).length;
    result.textContent = inputs.length + '칸 중 ' + n + '칸 정답입니다.';
  });
  passage.addEventListener('input', () => { result.textContent = ''; });
  group.append(passage, check, result, details('정답과 해설',
    ...task.answers.map((answer, i) => paragraph((i + 1) + '. ' + answer + ' — ' + task.notes[i]))));
}

function orderSentence(group, task) {
  const tokens = element('div', undefined, { class: 'word-bank', lang: 'en' });
  const built = element('div', undefined, { class: 'word-bank', lang: 'en', 'aria-label': '선택한 어구' });
  const check = button('채점하기', true), reset = button('초기화'), result = status();
  const actions = element('div', undefined, { class: 'actions' });
  const choices = task.tokens.map(text => {
    const choice = button(text);
    choice.addEventListener('click', () => {
      const previouslyChosen = choice.parentElement === built;
      (previouslyChosen ? tokens : built).append(choice);
      result.textContent = '';
      choice.focus();
    });
    tokens.append(choice);
    return choice;
  });
  reset.addEventListener('click', () => {
    tokens.append(...choices);
    result.textContent = '';
  });
  check.addEventListener('click', () => {
    const norm = value => value.replace(/[?.!]$/, '').toLowerCase().trim();
    if (built.children.length !== task.tokens.length) {
      result.textContent = '모든 어구를 선택하세요.';
      return;
    }
    const answer = [...built.children].map(item => item.textContent).join(' ');
    result.textContent = norm(answer) === norm(task.answer) ? '정답입니다.' : '어순을 다시 확인하세요.';
  });
  actions.append(check, reset);
  group.append(paragraph(task.text, true), paragraph('어구를 순서대로 선택하세요. 아래로 옮긴 어구를 다시 누르면 선택이 취소됩니다.'),
    tokens, built, actions, result, details('정답과 해설', paragraph(task.answer, true), paragraph(task.note)));
}

function player(task) {
  if (task.id.startsWith('plus-')) {
    const panel = element('div');
    const actions = element('div', undefined, { class: 'actions' });
    const play = button('음성 재생', true), stop = button('정지'), result = status();
    result.classList.add('speech-status');
    actions.append(play, stop);
    panel.append(actions, result);
    play.addEventListener('click', () => {
      if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) {
        result.textContent = '이 브라우저에서는 음성 읽기를 지원하지 않습니다.';
        return;
      }
      cancelSpeech();
      for (const audio of content.querySelectorAll('audio')) audio.pause();
      const voices = speechSynthesis.getVoices().filter(voice => /^en-(US|GB|AU|CA)/i.test(voice.lang));
      const preferred = voices.filter(voice => voice.lang === 'en-US');
      const speakers = preferred.length >= 2 ? preferred : voices;
      const queue = task.lines.map(line => {
        const speech = new SpeechSynthesisUtterance(line.text);
        speech.voice = speakers[line.speaker] ?? speakers[0] ?? null;
        speech.lang = speech.voice?.lang ?? 'en-US';
        speech.rate = 0.94;
        return speech;
      });
      activeSpeech = queue;
      function speakLine(index) {
        if (activeSpeech !== queue) return;
        if (index === queue.length) {
          activeSpeech = [];
          result.textContent = '';
          return;
        }
        const utterance = queue[index];
        utterance.onend = () => speakLine(index + 1);
        utterance.onerror = () => {
          if (activeSpeech === queue) {
            cancelSpeech();
            result.textContent = '영어 음성을 재생할 수 없습니다. 브라우저 또는 기기의 영어 음성 설정을 확인하세요.';
          }
        };
        speechSynthesis.speak(utterance);
      }
      result.textContent = '재생 중입니다.';
      speakLine(0);
    });
    stop.addEventListener('click', () => { cancelSpeech(); });
    panel.append(details('음성 스크립트', ...task.lines.map(line => paragraph(line.text, true))));
    return panel;
  }
  const audio = element('audio', undefined, {
    src: '/toefl/media/' + task.id + '.mp3', controls: '', preload: 'none', 'aria-label': '연습 음성'
  });
  audio.addEventListener('play', () => {
    cancelSpeech();
    for (const other of content.querySelectorAll('audio')) if (other !== audio) other.pause();
  });
  return audio;
}

function cancelSpeech() {
  if (activeSpeech.length) {
    activeSpeech = [];
    window.speechSynthesis?.cancel();
    for (const status of content.querySelectorAll('.speech-status')) status.textContent = '';
  }
}

function recordingControls(group) {
  const start = button('녹음 시작', true), stop = button('녹음 정지');
  stop.disabled = true;
  const actions = element('div', undefined, { class: 'actions' });
  const result = status();
  const review = element('audio', undefined, { controls: '', hidden: '', 'aria-label': '내 녹음' });
  actions.append(start, stop);
  group.append(actions, result, review);
  start.addEventListener('click', async () => {
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      result.textContent = '이 브라우저에서는 녹음을 지원하지 않습니다. 직접 소리 내어 말해 보세요.';
      return;
    }
    if (recorder?.state === 'recording') {
      result.textContent = '진행 중인 녹음을 먼저 정지하세요.';
      return;
    }
    cancelSpeech();
    for (const audio of content.querySelectorAll('audio')) audio.pause();
    start.disabled = true;
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!group.isConnected || recorder?.state === 'recording') {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      const capture = new MediaRecorder(stream);
      recorder = capture;
      const chunks = [];
      capture.addEventListener('dataavailable', event => { if (event.data.size) chunks.push(event.data); });
      capture.addEventListener('stop', () => {
        stream.getTracks().forEach(track => track.stop());
        start.disabled = false;
        stop.disabled = true;
        if (!group.isConnected) return;
        if (review.src) URL.revokeObjectURL(review.src);
        recordingURL = URL.createObjectURL(new Blob(chunks, { type: capture.mimeType }));
        review.src = recordingURL;
        review.hidden = false;
        result.textContent = '녹음을 다시 들으며 아래 점검 항목과 비교하세요.';
      });
      capture.start();
      stop.disabled = false;
      result.textContent = '녹음 중입니다.';
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      start.disabled = false;
      result.textContent = '마이크 권한을 확인하거나 직접 소리 내어 연습하세요.';
    }
  });
  stop.addEventListener('click', () => { if (recorder?.state === 'recording') recorder.stop(); });
}

function openResponse(group, task, speaking) {
  group.append(paragraph(task.text, !speaking));
  if (speaking) {
    group.append(player(task));
    recordingControls(group);
  } else {
    const id = 'draft-' + task.id;
    const label = element('label', '답안 작성', { for: id });
    const draft = element('textarea', undefined, { id, lang: 'en', spellcheck: 'false' });
    const count = paragraph('0단어');
    draft.addEventListener('input', () => {
      count.textContent = (draft.value.trim().match(/\S+/g)?.length ?? 0) + '단어';
    });
    group.append(label, draft, count);
  }
  const list = element('ul');
  list.append(...task.check.map(item => element('li', item)));
  group.append(details(speaking ? '예시 답안과 자기 점검' : '모범 답안과 자기 점검', paragraph(task.model, true), list));
}

function pagination(slug, page, pages, position) {
  const nav = element('nav', undefined, { class: 'pages', 'aria-label': position + ' 페이지 이동' });
  if (page > 1) nav.append(link('이전', slug + '/' + (page - 1)));
  const select = element('select', undefined, { 'aria-label': '연습 페이지' });
  for (let index = 1; index <= pages; index++) {
    select.append(element('option', index + ' / ' + pages + '쪽', { value: index }));
  }
  select.value = page;
  select.addEventListener('change', () => { location.hash = slug + '/' + select.value; });
  nav.append(select);
  if (page < pages) nav.append(link('다음', slug + '/' + (page + 1)));
  return nav;
}

function renderTopic(topic, slug, requestedPage) {
  content.append(element('h1', topic.ko), element('p', topic.label, { lang: 'en' }), element('p', topic.tip, { class: 'tip' }));
  const pages = Math.ceil(topic.sets.length / pageSize);
  const page = Math.max(1, Math.min(pages, Number(requestedPage) || 1));
  const first = (page - 1) * pageSize;
  const visible = topic.sets.slice(first, first + pageSize);
  content.append(paragraph('총 ' + formatCount(topic.sets.reduce((n, task) => n + itemCount(task), 0)) +
    '문항 · 연습 ' + (first + 1) + '–' + (first + visible.length)));
  if (pages > 1) content.append(pagination(slug, page, pages, '상단'));
  for (const [i, task] of visible.entries()) {
    const group = element('section', undefined, { class: 'group', id: task.id });
    group.append(element('h2', '연습 ' + (first + i + 1)));
    if (task.answers) missingWords(group, task);
    else if (task.tokens) orderSentence(group, task);
    else if (task.model) openResponse(group, task, topic.area === 'speaking');
    else {
      if (task.text) group.append(paragraph(task.text, true));
      if (task.lines) group.append(player(task));
      objective(group, task);
      if (task.lines && !task.id.startsWith('plus-')) group.append(details('음성 스크립트', ...task.lines.map(line => paragraph(line.text, true))));
    }
    content.append(group);
  }
  if (pages > 1) content.append(pagination(slug, page, pages, '하단'));
}

async function render() {
  const hash = location.hash.slice(1);
  if (hash === 'content' || document.getElementById(hash)?.classList.contains('group')) return;
  const [slug, page] = hash.split('/');
  cancelSpeech();
  if (recorder?.state === 'recording') recorder.stop();
  for (const audio of content.querySelectorAll('audio')) {
    audio.pause();
    if (audio.src.startsWith('blob:')) URL.revokeObjectURL(audio.src);
  }
  if (recordingURL) { URL.revokeObjectURL(recordingURL); recordingURL = undefined; }
  content.replaceChildren();
  for (const anchor of menu.querySelectorAll('a')) {
    if (anchor.hash === '#' + slug || (anchor.hash === '#start' && !hash)) anchor.setAttribute('aria-current', 'page');
    else anchor.removeAttribute('aria-current');
  }
  const topic = topics.get(slug);
  if (topic) {
    if (!topic.expanded) {
      content.append(element('p', '연습 문제를 불러오는 중입니다.', { role: 'status' }));
      try {
        topic.expansion ??= fetch('/toefl/practice/' + slug + '.json?v=2').then(response => {
          if (!response.ok) throw new Error('Practice unavailable');
          return response.json();
        });
        const extra = await topic.expansion;
        if (location.hash.slice(1) !== hash) return;
        if (!topic.expanded) {
          topic.sets = [...topic.sets, ...extra];
          topic.expanded = true;
        }
      } catch {
        topic.expansion = undefined;
        if (location.hash.slice(1) !== hash) return;
        content.replaceChildren();
        content.append(element('p', '추가 문제를 불러오지 못했습니다. 새로고침하면 다시 시도할 수 있습니다.', { role: 'status' }));
      }
      if (topic.expanded) content.replaceChildren();
    }
    renderTopic(topic, slug, /^\d+$/.test(page) ? page : 1);
  }
  else {
    const area = sections.get(hash);
    content.append(element('h1', area ? 'TOEFL ' + area.title : 'TOEFL iBT 연습'));
    content.append(paragraph(area
      ? '출제 유형을 고른 뒤, 안내와 예제 문제를 순서대로 학습하세요.'
      : '2026년 1월 개편 이후의 4개 영역, 12개 출제 유형을 4,800문항으로 연습합니다. 읽기 2,000문항, 듣기 1,880문항, 말하기 440문항, 쓰기 480문항입니다.'));
    const areas = area ? [area] : [...sections.values()];
    for (const section of areas) {
      const list = element('ul');
      content.append(element('h2', section.title), list);
      for (const [slug, item] of Object.entries(section.types)) {
        const li = element('li');
        li.append(link(item.label + ' · ' + item.ko, slug));
        list.append(li);
      }
    }
    if (!area) {
      const source = element('a', 'ETS 시험 형식 안내', { href: 'https://www.ets.org/toefl/test-takers/ibt/about/content.html?version=after-jan-2026' });
      content.append(paragraph('같은 주제를 여러 출제 방식으로 연습할 수 있습니다. 새 듣기·말하기 음성은 브라우저의 영어 음성을 사용합니다. 페이지를 이동하기 전에 말하기 녹음과 쓰기 답안을 확인하세요.'), source);
    }
  }
  if (compact.matches) menuPanel.open = false;
  content.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

try {
  const response = await fetch('/toefl/bank.json');
  if (!response.ok) throw new Error('Question bank unavailable');
  const bank = await response.json();
  menu.append(link('교재 안내', 'start'));
  for (const [area, section] of Object.entries(bank)) {
    sections.set(area, section);
    const title = element('p');
    title.append(link(section.title, area));
    menu.append(title);
    for (const [slug, topic] of Object.entries(section.types)) {
      topics.set(slug, { ...topic, area });
      menu.append(link(topic.label, slug));
    }
  }
  addEventListener('hashchange', render);
  render();
} catch {
  content.replaceChildren(element('p', '교재를 불러오지 못했습니다. 새로고침해 주세요.', { role: 'status' }));
}
