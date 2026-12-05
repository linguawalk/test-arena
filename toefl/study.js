const menu = document.querySelector('#types');
const content = document.querySelector('#content');
const compact = matchMedia('(max-width: 760px)');
const menuPanel = document.querySelector('#menu');
if (compact.matches) menuPanel.open = false;
compact.addEventListener('change', ({ matches }) => { menuPanel.open = !matches; });

const sections = new Map();
const topics = new Map();
let recorder;
let recordingURL;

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
  const audio = element('audio', undefined, {
    src: '/toefl/media/' + task.id + '.mp3', controls: '', preload: 'none', 'aria-label': '연습 음성'
  });
  audio.addEventListener('play', () => {
    for (const other of content.querySelectorAll('audio')) if (other !== audio) other.pause();
  });
  return audio;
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

function renderTopic(topic) {
  content.append(element('h1', topic.ko), element('p', topic.label, { lang: 'en' }), element('p', topic.tip, { class: 'tip' }));
  for (const [i, task] of topic.sets.entries()) {
    const group = element('section', undefined, { class: 'group', id: task.id });
    group.append(element('h2', '연습 ' + (i + 1)));
    if (task.answers) missingWords(group, task);
    else if (task.tokens) orderSentence(group, task);
    else if (task.model) openResponse(group, task, topic.area === 'speaking');
    else {
      if (task.text) group.append(paragraph(task.text, true));
      if (task.lines) group.append(player(task));
      objective(group, task);
      if (task.lines) group.append(details('음성 스크립트', ...task.lines.map(line => paragraph(line.text, true))));
    }
    content.append(group);
  }
}

function render() {
  const hash = location.hash.slice(1);
  if (hash === 'content' || document.getElementById(hash)?.classList.contains('group')) return;
  if (recorder?.state === 'recording') recorder.stop();
  for (const audio of content.querySelectorAll('audio')) {
    audio.pause();
    if (audio.src.startsWith('blob:')) URL.revokeObjectURL(audio.src);
  }
  if (recordingURL) { URL.revokeObjectURL(recordingURL); recordingURL = undefined; }
  content.replaceChildren();
  for (const anchor of menu.querySelectorAll('a')) {
    if (anchor.hash === location.hash || (anchor.hash === '#start' && !hash)) anchor.setAttribute('aria-current', 'page');
    else anchor.removeAttribute('aria-current');
  }
  const topic = topics.get(hash);
  if (topic) renderTopic(topic);
  else {
    const area = sections.get(hash);
    content.append(element('h1', area ? 'TOEFL ' + area.title : 'TOEFL iBT 연습'));
    content.append(paragraph(area
      ? '출제 유형을 고른 뒤, 안내와 예제 문제를 순서대로 학습하세요.'
      : '2026년 1월 개편 이후의 4개 영역, 12개 출제 유형을 연습합니다. 영역별 풀이 안내, 정답과 해설, 말하기·쓰기 자기 점검을 제공합니다.'));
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
      content.append(paragraph('영역별 연습 교재입니다. 말하기 녹음과 쓰기 답안은 현재 화면에서만 확인할 수 있습니다.'), source);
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
