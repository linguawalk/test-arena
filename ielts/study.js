const areas = {
  listening: ['듣기', 'Listening', {
    mc: '객관식', matching: '짝짓기', map: '지도·평면도 라벨', forms: '양식·노트 등 완성',
    sentence: '문장 완성', short: '단답형',
  }],
  reading: ['읽기', 'Reading', {
    mc: '객관식', tf: '지문 정보 판단 · T/F/NG', yn: '필자의 주장 판단 · Y/N/NG',
    information: '세부 정보가 있는 문단 찾기', headings: '문단 제목 짝짓기',
    features: '인물·특징 짝짓기', endings: '문장 뒷부분 짝짓기',
    sentence: '문장 완성', summary: '요약문·노트 등 완성', diagram: '도식 라벨', short: '단답형',
  }],
  writing: ['쓰기', 'Writing', { 'task-1': 'Task 1 · 시각 자료 요약', 'task-2': 'Task 2 · 에세이' }],
  speaking: ['말하기', 'Speaking', {
    'part-1': 'Part 1 · 일상 인터뷰', 'part-2': 'Part 2 · 주제 카드 발표', 'part-3': 'Part 3 · 심화 토론',
  }],
};
const guidance = {
  listening: {
    mc: '보기가 어떻게 다른지 먼저 확인하세요. 취소되거나 수정된 정보에 주의하세요.',
    matching: '선택지의 핵심을 먼저 읽고, 녹음에서 같은 뜻을 다른 표현으로 말할 때 연결하세요.',
    map: '지도 위쪽의 북쪽과 출입구를 먼저 찾으세요. 방향이나 위치 관계를 들으며 표시를 따라가세요.',
    forms: '빈칸 앞뒤에서 필요한 이름, 수치, 단위를 예상하고 지시된 단어 수 안에서 답하세요.',
    sentence: '빈칸을 채웠을 때 문장이 자연스러운지 확인하고 녹음에 나온 표현을 사용하세요.',
    short: '질문의 의문사가 요구하는 정보에 집중하고 답을 짧게 적으세요.',
  },
  reading: {
    mc: '선택지를 고르기 전에 지문에서 근거 문장을 찾으세요.',
    tf: '지문과 일치하면 True, 반대이면 False, 판단할 근거가 없으면 Not Given입니다.',
    yn: '객관적 사실과 글쓴이의 입장을 구분하세요. 글쓴이의 입장과 일치하면 Yes, 반대하면 No, 언급이 없으면 Not Given입니다.',
    information: '문단의 주제보다 예시, 이유, 비교 등 질문에서 요구하는 세부 정보를 찾으세요.',
    headings: '문단의 첫 문장과 마지막 문장을 읽고, 문단 전체를 포괄하는 제목을 고르세요.',
    features: '고유명사나 분류를 찾은 다음 앞뒤 문장에 나온 귀속 관계를 확인하세요.',
    endings: '이어 붙인 문장의 문법과 의미가 모두 맞고 원문에 근거가 있는지 확인하세요.',
    sentence: '빈칸에 필요한 품사를 예상하고 지문에서 해당 어구를 찾아 옮기세요.',
    summary: '요약문의 순서를 따라 지문을 훑고, 각 빈칸의 단어 수 제한을 확인하세요.',
    diagram: '도식에서 표시된 위치나 절차를 먼저 확인한 다음, 지문의 설명을 대응시키세요.',
    short: '질문에 필요한 정보만 지문에서 찾아 적으세요.',
  },
  writing: {
    'task-1': '약 20분을 사용해 150단어 이상을 쓰세요. 개요를 제시한 뒤 관련 수치나 변화를 묶어 비교하세요.',
    'task-2': '약 40분을 사용해 250단어 이상을 쓰세요. 질문의 모든 요구에 답하고 입장과 근거를 연결하세요.',
  },
  speaking: {
    'part-1': '짧게 직접 답한 뒤 이유나 예를 하나 덧붙여 보세요.',
    'part-2': '1분 안에 말할 순서를 메모한 뒤 최대 2분간 발표해 보세요.',
    'part-3': '개인 경험에서 한 걸음 더 나아가 사회적 이유, 비교, 반례를 들어 보세요.',
  },
};
const content = document.querySelector('#content');
const menu = document.querySelector('#types');
const menuPanel = document.querySelector('#menu');
const compact = matchMedia('(max-width: 760px)');
const cache = new Map();
const rounds = 40;
let counts;
let activeAudio;
let activeRecorder;
let reviewURLs = [];
let renderVersion = 0;

function node(tag, text, attrs = {}) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  return element;
}

const link = (text, href) => node('a', text, { href: '#' + href });
const button = (text, primary = false) => node('button', text, { type: 'button', class: primary ? 'primary' : '' });
const status = () => node('p', undefined, { class: 'status', role: 'status' });
const source = text => node('p', text, { class: 'source-text', lang: 'en' });
const english = text => node('p', text, { lang: 'en' });
const num = count => count.toLocaleString('ko-KR');

function details(title, ...children) {
  const panel = node('details');
  panel.append(node('summary', title), ...children);
  return panel;
}

function stopAudio() {
  if (!activeAudio) return;
  const { queue, result } = activeAudio;
  activeAudio = null;
  if (queue.length) window.speechSynthesis?.cancel();
  result.textContent = '';
}

function player(lines, label = '음성 재생') {
  const panel = node('div', undefined, { class: 'actions' });
  const play = button(label, true), stop = button('정지'), result = status();
  panel.append(play, stop, result);
  play.addEventListener('click', () => {
    if (activeRecorder?.state === 'recording') {
      result.textContent = '녹음을 정지한 다음 음성을 재생해 주세요.';
      return;
    }
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) {
      result.textContent = '이 브라우저에서는 영어 음성 읽기를 지원하지 않습니다.';
      return;
    }
    stopAudio();
    for (const recording of content.querySelectorAll('audio')) recording.pause();
    const british = speechSynthesis.getVoices().filter(voice => voice.lang.startsWith('en-GB'));
    const englishVoices = speechSynthesis.getVoices().filter(voice => /^en-/i.test(voice.lang));
    const voices = british.length >= 2 ? british : englishVoices;
    const queue = lines.flatMap(line => (line.text.match(/[^.!?]+[.!?]*|[.!?]+/g) ?? [line.text]).map(sentence => {
      const utterance = new SpeechSynthesisUtterance(sentence.trim());
      utterance.voice = voices[line.speaker] ?? voices[0] ?? null;
      utterance.lang = utterance.voice?.lang ?? 'en-GB';
      utterance.rate = 0.94;
      return utterance;
    })).filter(utterance => utterance.text);
    const playback = { queue, result };
    activeAudio = playback;
    function next(index) {
      if (activeAudio !== playback) return;
      if (index === queue.length) {
        activeAudio = null;
        result.textContent = '재생 완료';
        return;
      }
      const utterance = queue[index];
      utterance.onend = () => next(index + 1);
      utterance.onerror = () => {
        if (activeAudio !== playback) return;
        stopAudio();
        result.textContent = '영어 음성을 재생할 수 없습니다. 기기나 브라우저의 음성 설정을 확인하세요.';
      };
      speechSynthesis.speak(utterance);
    }
    result.textContent = '재생 중입니다.';
    next(0);
  });
  stop.addEventListener('click', stopAudio);
  return panel;
}

function dataTable(format) {
  const table = node('table');
  const header = node('tr');
  header.append(node('th', 'Category', { scope: 'col' }),
    ...format.series.map(series => node('th', series.name, { scope: 'col' })));
  const head = node('thead');
  head.append(header);
  const body = node('tbody');
  format.labels.forEach((label, index) => {
    const row = node('tr');
    row.append(node('th', label, { scope: 'row' }), ...format.series.map(series => node('td', series.values[index])));
    body.append(row);
  });
  table.append(head, body);
  return table;
}

function chart(format) {
  if (format.kind === 'pie') {
    const colors = ['#25366d', '#386d9b', '#9c5634', '#376e55'];
    let start = 0;
    const slices = format.series[0].values.map((value, i) => {
      const stop = start + value;
      const slice = colors[i] + ' ' + start + '% ' + stop + '%';
      start = stop;
      return slice;
    });
    const pie = node('div', undefined, { class: 'pie', 'aria-hidden': 'true' });
    pie.style.background = 'conic-gradient(' + slices.join(', ') + ')';
    const legend = node('ul', undefined, { class: 'legend' });
    format.labels.forEach((label, i) => {
      const key = node('li', label + ' ' + format.series[0].values[i] + '%');
      key.style.setProperty('--swatch', colors[i]);
      legend.append(key);
    });
    const panel = node('div', undefined, { class: 'chart-pie' });
    panel.append(pie, legend);
    return panel;
  }
  const svgNode = (tag, props, label) => {
    const item = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name, value] of Object.entries(props)) item.setAttribute(name, value);
    if (label !== undefined) item.textContent = label;
    return item;
  };
  const svg = svgNode('svg', { viewBox: '0 0 480 245', 'aria-hidden': 'true', class: 'chart-svg' });
  const ceiling = Math.ceil(Math.max(...format.series.flatMap(series => series.values)) / 50) * 50;
  const x = index => 90 + index * 102, y = value => 200 - value / ceiling * 170;
  for (let value = 0; value <= ceiling; value += 50) {
    svg.append(svgNode('line', { x1: 45, y1: y(value), x2: 455, y2: y(value), stroke: '#d8e0ed' }),
      svgNode('text', { x: 38, y: y(value) + 4, 'text-anchor': 'end' }, value));
  }
  format.labels.forEach((label, index) => svg.append(svgNode('text', {
    x: x(index), y: 225, 'text-anchor': 'middle',
  }, label)));
  const colors = ['#25366d', '#9c5634'];
  for (const [index, series] of format.series.entries()) {
    if (format.kind === 'line') {
      svg.append(svgNode('polyline', { fill: 'none', stroke: colors[index], 'stroke-width': 3,
        points: series.values.map((v, i) => x(i) + ',' + y(v)).join(' ') }));
      series.values.forEach((value, i) => svg.append(svgNode('circle', { cx: x(i), cy: y(value), r: 4, fill: colors[index] })));
    } else {
      series.values.forEach((value, i) => svg.append(svgNode('rect', {
        x: x(i) - 24 + index * 25, y: y(value), height: 200 - y(value), width: 22, fill: colors[index],
      })));
    }
  }
  const legend = node('ul', undefined, { class: 'legend' });
  format.series.forEach((series, i) => {
    const key = node('li', series.name);
    key.style.setProperty('--swatch', colors[i]);
    legend.append(key);
  });
  const panel = node('div');
  panel.append(svg, legend, details('수치 표 보기', dataTable(format)));
  return panel;
}

function visual(format) {
  const panel = node('div', undefined, { class: 'visual', lang: 'en' });
  if (format.kind === 'map') {
    const map = node('div', undefined, { class: 'map', 'aria-label': 'Site plan, north at the top' });
    map.append(node('strong', '↑ North', { class: 'span' }),
      ...format.labels.slice(0, 3).map(label => node('div', label, { class: 'map-stop' })),
      node('div', 'North path', { class: 'span path' }),
      node('div', 'Main walkway', { class: 'span walkway' }),
      node('div', 'South path', { class: 'span path' }), node('div', format.labels[3], { class: 'map-stop' }),
      node('div', 'Entrance', { class: 'map-stop' }), node('div', format.labels[4], { class: 'map-stop' }));
    panel.append(map);
  } else if (format.kind === 'flow') {
    const flow = node('ol', undefined, { class: 'flow' });
    flow.append(...format.labels.map(label => node('li', label)));
    panel.append(flow);
  } else if (format.kind === 'plans') {
    const grid = node('div', undefined, { class: 'plans' });
    for (const [label, rooms] of [['Before', format.before], ['After', format.after]]) {
      const block = node('section');
      const inner = node('div', undefined, { class: 'rooms' });
      inner.append(...rooms.map((room, i) => node('div', room, { 'aria-label': format.labels[i] + ': ' + room })));
      block.append(node('strong', label + ' · ↑ North'), inner);
      grid.append(block);
    }
    panel.append(grid);
  } else {
    panel.append(format.kind === 'table' ? dataTable(format) : chart(format));
  }
  return panel;
}

const normalise = value => value.normalize('NFKC').trim().toLowerCase().replace(/[’]/g, "'").replace(/\s+/g, ' ');

function objective(group, start) {
  const panel = node('section', undefined, { class: 'group' });
  panel.append(node('h3', group.title, { lang: 'en' }));
  if (group.instruction) panel.append(english(group.instruction));
  if (group.visual) panel.append(visual(group.visual));
  const getAnswers = [];
  const solutions = [];
  for (const [index, q] of group.questions.entries()) {
    const field = node('fieldset', undefined, { lang: 'en' });
    const questionNo = start + index;
    field.append(node('legend', questionNo + '. ' + q.prompt));
    if (q.options) {
      for (const option of q.options) {
        const label = node('label', undefined, { class: 'choice' });
        label.append(node('input', undefined, { type: 'radio', name: 'q-' + questionNo, value: option }),
          node('span', option));
        field.append(label);
      }
      getAnswers.push(() => field.querySelector('input:checked')?.value ?? '');
    } else if (group.choices) {
      const input = node('select', undefined, { 'aria-label': 'Answer ' + questionNo });
      input.append(node('option', 'Select an answer', { value: '' }),
        ...group.choices.map(choice => node('option', choice, { value: choice })));
      field.append(input);
      getAnswers.push(() => input.value);
    } else {
      const input = node('input', undefined, { type: 'text', 'aria-label': 'Answer ' + questionNo,
        autocomplete: 'off', spellcheck: 'false' });
      field.append(input);
      getAnswers.push(() => input.value);
    }
    panel.append(field);
    solutions.push(node('p', questionNo + '. ' + q.answer + ' — ' + q.note));
  }
  const check = button('채점하기', true), result = status();
  check.addEventListener('click', () => {
    const answers = getAnswers.map(get => normalise(get()));
    const score = group.questions.filter((q, i) => [q.answer, ...(q.alternatives ?? [])]
      .some(answer => normalise(answer) === answers[i])).length;
    const blank = answers.filter(answer => !answer).length;
    result.textContent = group.questions.length + '문항 중 ' + score + '문항 정답' + (blank ? ' · 미응답 ' + blank + '문항' : '');
  });
  panel.addEventListener('input', () => { result.textContent = ''; });
  panel.append(check, result, details('정답과 해설', ...solutions));
  return panel;
}

function recorder() {
  const wrapper = node('div'), controls = node('div', undefined, { class: 'actions' });
  const begin = button('녹음 시작', true), finish = button('녹음 정지'), result = status();
  const review = node('audio', undefined, { hidden: '', controls: '', 'aria-label': '내 녹음' });
  controls.append(begin, finish);
  wrapper.append(controls, result, review);
  review.addEventListener('play', stopAudio);
  finish.disabled = true;
  begin.addEventListener('click', async () => {
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      result.textContent = '이 브라우저에서는 녹음을 지원하지 않습니다.';
      return;
    }
    if (activeRecorder?.state === 'recording') {
      result.textContent = '진행 중인 녹음을 먼저 정지하세요.';
      return;
    }
    stopAudio();
    begin.disabled = true;
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!wrapper.isConnected || activeRecorder?.state === 'recording') {
        stream.getTracks().forEach(track => track.stop());
        begin.disabled = false;
        return;
      }
      const capture = new MediaRecorder(stream);
      activeRecorder = capture;
      const chunks = [];
      capture.addEventListener('dataavailable', event => { if (event.data.size) chunks.push(event.data); });
      capture.addEventListener('stop', () => {
        if (activeRecorder === capture) activeRecorder = undefined;
        stream.getTracks().forEach(track => track.stop());
        begin.disabled = false;
        finish.disabled = true;
        if (!wrapper.isConnected || !chunks.length) return;
        if (review.src) URL.revokeObjectURL(review.src);
        const url = URL.createObjectURL(new Blob(chunks, { type: capture.mimeType }));
        reviewURLs.push(url);
        review.src = url;
        review.hidden = false;
        result.textContent = '녹음을 다시 들으며 점검해 보세요.';
      });
      finish.onclick = () => { if (capture.state === 'recording') capture.stop(); };
      capture.start();
      finish.disabled = false;
      result.textContent = '녹음 중입니다.';
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      begin.disabled = false;
      result.textContent = '마이크를 사용할 수 없습니다. 브라우저 권한을 확인해 주세요.';
    }
  });
  return wrapper;
}

function production(exercise, area, id) {
  const panel = node('section', undefined, { class: 'group' });
  panel.append(node('h2', exercise.title, { lang: 'en' }), source(exercise.prompt));
  if (exercise.visual) panel.append(visual(exercise.visual));
  if (area === 'writing') {
    const field = node('textarea', undefined, { lang: 'en', id, spellcheck: 'false' });
    const result = status();
    const updateCount = () => {
      const words = field.value.trim().match(/\S+/g)?.length ?? 0;
      result.textContent = words + '단어 / 최소 ' + exercise.minimum + '단어';
    };
    field.addEventListener('input', updateCount);
    updateCount();
    panel.append(node('label', '답안 작성', { for: id }), field, result);
  } else {
    if (exercise.speaking) {
      const list = node('ol', undefined, { lang: 'en' });
      for (const [index, { question }] of exercise.speaking.entries()) {
        const item = node('li', question);
        item.append(player([{ text: question, speaker: 0 }], (index + 1) + '번 질문 듣기'));
        list.append(item);
      }
      panel.append(list);
    }
    panel.append(recorder());
  }
  const check = node('ul');
  check.append(...exercise.check.map(item => node('li', item)));
  const samples = exercise.speaking ? exercise.speaking.map(({ model }, i) => source((i + 1) + '. ' + model)) : [source(exercise.model)];
  panel.append(details('예시 답안과 자기 점검', ...samples, check));
  return panel;
}

function practice(text, selectedType, first) {
  const panel = node('section', undefined, { class: 'group' });
  panel.append(node('h2', text.title, { lang: 'en' }));
  if (text.audio) panel.append(player(text.audio));
  else panel.append(...text.paragraphs.map(source));
  let number = first;
  for (const group of text.groups) {
    if (group.type === selectedType) panel.append(objective(group, number));
    number += group.questions.length;
  }
  if (text.audio) panel.append(details('음성 스크립트', ...text.audio.map(line => english(line.text))));
  return panel;
}

function route(area, type, page) {
  return area + (type ? '/' + type : '') + (page > 1 ? '/' + page : '');
}

function pagination(area, type, current, position) {
  const nav = node('nav', undefined, { class: 'pages', 'aria-label': position + ' 회차 선택' });
  if (current > 1) nav.append(link('이전 회차', route(area, type, current - 1)));
  const select = node('select', undefined, { 'aria-label': '연습 회차' });
  for (let i = 1; i <= rounds; i++) select.append(node('option', i + ' / ' + rounds + '회', { value: i }));
  select.value = current;
  select.addEventListener('change', () => { location.hash = route(area, type, Number(select.value)); });
  nav.append(select);
  if (current < rounds) nav.append(link('다음 회차', route(area, type, current + 1)));
  return nav;
}

function overview() {
  content.append(node('h1', 'IELTS Academic 연습'), node('p',
    '학습할 영역과 출제 유형을 고른 뒤 1~40회차를 선택하세요.'));
  const list = node('ul', undefined, { class: 'overview' });
  for (const [key, [title, en]] of Object.entries(areas)) {
    const unit = key === 'writing' ? '과제' : key === 'speaking' ? '파트' : '문항';
    const total = Object.values(counts[key]).reduce((sum, amount) => sum + amount, 0);
    const item = node('li');
    item.append(link(title + ' · ' + en, key), node('span', num(total) + unit));
    list.append(item);
  }
  content.append(list, node('p', '듣기·읽기는 채점과 해설을, 쓰기·말하기는 예시 답안과 자기 점검 항목을 제공합니다. 새 회차에서는 답안과 녹음이 초기화됩니다.'),
    node('p', '같은 프로젝트를 여러 형식으로 연습합니다. 듣기와 말하기 질문은 기기에서 제공하는 영어 음성으로 읽어 줍니다.'),
    node('a', 'IELTS 공식 시험 형식', { href: 'https://ielts.org/take-a-test/test-types/ielts-academic-test/' }));
}

function areaIndex(area, [title, englishTitle, types]) {
  content.append(node('h1', title + ' · ' + englishTitle),
    node('p', '연습할 출제 유형을 선택하세요.'));
  const list = node('ul', undefined, { class: 'overview' });
  const unit = area === 'writing' ? '과제' : area === 'speaking' ? '파트' : '문항';
  for (const [key, label] of Object.entries(types)) {
    const item = node('li');
    item.append(link(label, route(area, key, 1)), node('span', num(counts[area][key]) + unit));
    list.append(item);
  }
  content.append(list);
}

async function render() {
  const hash = location.hash.slice(1);
  if (hash === 'content') return;
  const stamp = ++renderVersion;
  stopAudio();
  if (activeRecorder?.state === 'recording') activeRecorder.stop();
  for (const url of reviewURLs) URL.revokeObjectURL(url);
  reviewURLs = [];
  content.replaceChildren();
  const [area, filter, last] = hash.split('/');
  const setting = Object.hasOwn(areas, area) ? areas[area] : null;
  const type = setting && Object.hasOwn(setting[2], filter) ? filter : '';
  const page = /^\d+$/.test(last) ? Math.max(1, Math.min(rounds, Number(last))) : 1;
  for (const anchor of menu.querySelectorAll('a')) {
    if (anchor.hash === '#' + (setting ? route(area, type, 1) : 'start')) anchor.setAttribute('aria-current', 'page');
    else anchor.removeAttribute('aria-current');
  }
  if (compact.matches) menuPanel.open = false;
  if (!setting) overview();
  else if (!type) areaIndex(area, setting);
  else {
    content.append(node('h1', setting[2][type]),
      node('p', guidance[area][type], { class: 'tip' }),
      node('p', '40회 전체 ' + num(counts[area][type]) + (area === 'writing' ? '과제' : area === 'speaking' ? '파트' : '문항')));
    content.append(pagination(area, type, page, '상단'));
    const body = node('div');
    body.append(node('p', '문제를 불러오는 중입니다.', { role: 'status' }));
    content.append(body);
    try {
      if (!cache.has(page)) {
        cache.set(page, fetch('/ielts/rounds/' + String(page).padStart(2, '0') + '.json?v=2').then(response => {
          if (!response.ok) throw new Error('Cannot load this round');
          return response.json();
        }));
      }
      const data = await cache.get(page);
      if (stamp !== renderVersion) return;
      body.replaceChildren();
      let start = 1;
      for (const [index, exercise] of data[area].entries()) {
        if (exercise.groups) {
          if (exercise.groups.some(group => group.type === type)) body.append(practice(exercise, type, start));
          start += exercise.groups.reduce((amount, group) => amount + group.questions.length, 0);
        } else if (type === exercise.type) body.append(production(exercise, area, 'draft-' + index));
      }
      content.append(pagination(area, type, page, '하단'));
    } catch {
      cache.delete(page);
      if (stamp !== renderVersion) return;
      body.replaceChildren(node('p', '연습 문제를 불러오지 못했습니다. 페이지를 새로고침해 주세요.', { role: 'status' }));
    }
  }
  content.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

try {
  const response = await fetch('/ielts/counts.json');
  if (!response.ok) throw new Error('Cannot load catalogue');
  counts = await response.json();
  menu.append(link('교재 안내', 'start'));
  for (const [area, [title, englishTitle, types]] of Object.entries(areas)) {
    const heading = node('p');
    heading.append(link(title + ' · ' + englishTitle, area));
    menu.append(heading);
    for (const [type, label] of Object.entries(types)) menu.append(link(label, area + '/' + type));
  }
  compact.addEventListener('change', event => { menuPanel.open = !event.matches; });
  addEventListener('hashchange', render);
  render();
} catch {
  content.replaceChildren(node('p', '교재를 불러오지 못했습니다. 페이지를 새로고침해 주세요.', { role: 'status' }));
}
