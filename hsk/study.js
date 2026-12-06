const areas = {
  listening: ['듣기', { picture: '듣고 그림 고르기', reply: '질문에 맞는 응답', 'dialogue-picture': '대화와 그림 연결',
    dialogue: '대화 이해', 'long-dialogue': '긴 대화 이해', monologue: '담화 이해',
    interview: '인터뷰 이해', 'listen-short': '듣기 단답' }],
  reading: ['읽기', { picture: '문장과 그림 연결', match: '문장·응답 짝짓기', fill: '빈칸 채우기',
    comprehension: '지문 이해', ordering: '문단 순서 배열', insert: '문장 삽입', 'read-short': '독해 단답' }],
  writing: ['쓰기', { characters: '병음을 보고 한자 쓰기', 'fill-characters': '문장 속 한자 쓰기',
    'picture-sentence': '그림과 제시어로 문장 쓰기', 'picture-story': '연속 그림 이야기',
    'short-essay': '짧은 글', essay: '주제 작문', practical: '실용문', chart: '표 자료 분석' }],
  speaking: ['말하기', { repeat: '듣고 따라 말하기', retell: '듣고 다시 설명하기', describe: '그림 설명',
    answer: '질문에 답하기', 'read-speak': '읽고 전달하기', 'listen-answer': '듣고 답하기' }],
  translation: ['번역', { 'written-translation': '영어→중국어 필기 번역', 'oral-translation': '영어→중국어 구두 번역' }],
};
const levels = ['1', '2', '3', '4', '5', '6', '7-9'];
const content = document.querySelector('#content');
const gradeNav = document.querySelector('#levels');
const typeNav = document.querySelector('#types');
const menu = document.querySelector('#menu');
const mobile = matchMedia('(max-width: 760px)');
let activePlayback;
let activeRecorder;
let reviewURLs = [];

function node(tag, text, attributes = {}) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  return element;
}
const link = (text, route) => node('a', text, { href: '#' + route });
const button = (text, primary = false) => node('button', text, { type: 'button', class: primary ? 'primary' : '' });
const status = () => node('p', undefined, { role: 'status', class: 'status' });
const passage = (text, lang = 'zh-Hans') => node('p', text, { lang, class: 'passage' });
const labelFor = level => (level === '7-9' ? '7~9' : level) + '급';

function details(label, ...items) {
  const element = node('details');
  element.append(node('summary', label), ...items);
  return element;
}

function stopAudio() {
  if (!activePlayback) return;
  activePlayback.result.textContent = '';
  activePlayback = undefined;
  window.speechSynthesis?.cancel();
}

function audio(lines, language) {
  const actions = node('div', undefined, { class: 'actions' });
  const play = button('음성 재생', true), stop = button('정지'), result = status();
  actions.append(play, stop, result);
  play.onclick = () => {
    if (activeRecorder?.state === 'recording') {
      result.textContent = '녹음을 정지한 다음 재생하세요.';
      return;
    }
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) {
      result.textContent = '이 브라우저에서는 음성 재생을 지원하지 않습니다.';
      return;
    }
    stopAudio();
    for (const replay of content.querySelectorAll('audio')) replay.pause();
    const voices = speechSynthesis.getVoices().filter(voice => voice.lang.toLowerCase().replace('_', '-') === language.toLowerCase());
    const queue = lines.map((text, index) => {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.voice = voices[index % 2] ?? voices[0] ?? null;
      utterance.lang = language;
      utterance.rate = 0.92;
      return utterance;
    });
    const playback = { queue, result };
    activePlayback = playback;
    function next(index) {
      if (activePlayback !== playback) return;
      if (index === queue.length) {
        activePlayback = undefined;
        result.textContent = '재생 완료';
        return;
      }
      const utterance = queue[index];
      utterance.onend = () => next(index + 1);
      utterance.onerror = () => {
        if (activePlayback !== playback) return;
        stopAudio();
        result.textContent = '음성을 재생할 수 없습니다. 기기의 언어별 음성 설정을 확인하세요.';
      };
      speechSynthesis.speak(utterance);
    }
    result.textContent = '재생 중입니다.';
    next(0);
  };
  stop.onclick = stopAudio;
  return actions;
}

function recorder() {
  const wrapper = node('div'), controls = node('div', undefined, { class: 'actions' });
  const begin = button('녹음 시작', true), finish = button('녹음 정지'), result = status();
  const review = node('audio', undefined, { hidden: '', controls: '', 'aria-label': '내 녹음' });
  controls.append(begin, finish);
  wrapper.append(controls, result, review);
  finish.disabled = true;
  review.onplay = stopAudio;
  begin.onclick = async () => {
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
      capture.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
      capture.onstop = () => {
        if (activeRecorder === capture) activeRecorder = undefined;
        stream.getTracks().forEach(track => track.stop());
        finish.disabled = true;
        begin.disabled = false;
        if (!wrapper.isConnected || !chunks.length) return;
        if (review.src) URL.revokeObjectURL(review.src);
        const url = URL.createObjectURL(new Blob(chunks, { type: capture.mimeType }));
        reviewURLs.push(url);
        review.src = url;
        review.hidden = false;
        result.textContent = '내 녹음을 다시 들어보세요.';
      };
      finish.onclick = () => { if (capture.state === 'recording') capture.stop(); };
      capture.start();
      finish.disabled = false;
      result.textContent = '녹음 중입니다.';
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      begin.disabled = false;
      result.textContent = '마이크를 사용할 수 없습니다. 권한을 확인하세요.';
    }
  };
  return wrapper;
}

function visual(item) {
  if (item.chart) {
    const table = node('table', undefined, { lang: 'zh-Hans' });
    table.append(node('caption', item.chart.title));
    const head = node('thead'), header = node('tr'), body = node('tbody');
    header.append(node('th', '时间', { scope: 'col' }), node('th', '人数', { scope: 'col' }));
    head.append(header);
    item.chart.labels.forEach((text, index) => {
      const row = node('tr');
      row.append(node('th', text, { scope: 'row' }), node('td', item.chart.values[index]));
      body.append(row);
    });
    table.append(head, body);
    return table;
  }
  const grid = node('ol', undefined, { class: 'pictures', 'aria-label': '문제 그림' });
  for (const image of item.images) grid.append(node('li', image));
  return grid;
}

function exercise(item, id, area, number) {
  const panel = node('section', undefined, { class: 'exercise' });
  panel.append(node('h2', '문제 ' + number));
  const englishAudio = item.type === 'oral-translation';
  if (item.audio.length) panel.append(audio(item.audio, englishAudio ? 'en-US' : 'zh-CN'));
  if (item.source) panel.append(passage(item.source, item.type === 'written-translation' ? 'en' : 'zh-Hans'));
  if ((Array.isArray(item.images) && item.images.length) || item.chart) panel.append(visual(item));
  const promptLanguage = area === 'translation' ? 'ko' : 'zh-Hans';
  if (item.options) {
    const field = node('fieldset');
    field.append(node('legend', item.prompt, { lang: promptLanguage }));
    item.options.forEach((option, i) => {
      const choice = node('label', undefined, { class: 'choice' });
      const text = item.images?.[option];
      choice.append(node('input', undefined, { type: 'radio', name: id, value: option }),
        text ? node('span', text, { class: 'choice-image', role: 'img', 'aria-label': option, lang: 'zh-Hans' })
             : node('span', String.fromCharCode(65 + i) + '. ' + option, { lang: 'zh-Hans' }));
      field.append(choice);
    });
    const check = button('정답 확인', true), result = status();
    check.onclick = () => {
      const chosen = field.querySelector('input:checked');
      result.textContent = !chosen ? '보기를 하나 선택하세요.' : chosen.value === item.answer ? '정답입니다.' : '오답입니다. 해설을 확인해 보세요.';
    };
    field.onchange = () => { result.textContent = ''; };
    panel.append(field, check, result, details('정답과 해설', passage(item.answer), node('p', item.note)));
  } else {
    panel.append(node('p', item.prompt, { lang: promptLanguage }));
    if (area === 'speaking' || englishAudio) panel.append(recorder());
    else {
      const draft = node(item.exact ? 'input' : 'textarea', undefined, { id, lang: 'zh-Hans', autocomplete: 'off' });
      const result = status();
      panel.append(node('label', '답안 작성', { for: id }), draft);
      if (item.exact) {
        const check = button('정답 확인', true);
        check.onclick = () => { result.textContent = draft.value.trim() === item.model ? '정답입니다.' : '한자 표기를 다시 확인하세요.'; };
        panel.append(check);
      } else if (item.minimum) {
        const count = () => {
          const chars = (draft.value.match(/\p{Script=Han}/gu) ?? []).length;
          result.textContent = '한자 ' + chars + '자 · 목표 ' + item.minimum + '자';
        };
        draft.oninput = count;
        count();
      }
      panel.append(result);
    }
    panel.append(details(item.exact ? '정답과 해설' : '예시 답안과 자기 점검', passage(item.model), node('p', item.note)));
  }
  if (item.audio.length) panel.append(details('음성 스크립트',
    ...item.audio.map(text => passage(text, englishAudio ? 'en' : 'zh-Hans'))));
  return panel;
}

function render(bank) {
  if (location.hash === '#content') return;
  const [requested, area, type] = location.hash.slice(1).split('/');
  const level = levels.includes(requested) ? requested : '1';
  const groups = bank[level];
  stopAudio();
  if (activeRecorder?.state === 'recording') activeRecorder.stop();
  for (const url of reviewURLs) URL.revokeObjectURL(url);
  reviewURLs = [];
  content.replaceChildren();
  gradeNav.replaceChildren();
  typeNav.replaceChildren();
  for (const grade of levels) {
    const tab = link(labelFor(grade), grade);
    if (grade === level) tab.setAttribute('aria-current', 'page');
    gradeNav.append(tab);
  }
  let selected;
  for (const [key, items] of Object.entries(groups)) {
    const [areaLabel, typeLabels] = areas[key];
    const heading = node('p'), areaLink = link(areaLabel, level + '/' + key);
    if (key === area && !type) areaLink.setAttribute('aria-current', 'page');
    heading.append(areaLink);
    typeNav.append(heading);
    for (const kind of new Set(items.map(item => item.type))) {
      const typeLink = link(typeLabels[kind], level + '/' + key + '/' + kind);
      if (key === area && kind === type) {
        typeLink.setAttribute('aria-current', 'page');
        selected = { label: typeLabels[kind], items: items.filter(item => item.type === kind) };
      }
      typeNav.append(typeLink);
    }
  }
  if (selected) {
    content.append(node('h1', labelFor(level) + ' ' + selected.label), node('p', selected.items.length + '문항'));
    selected.items.forEach((item, i) => content.append(exercise(item, 'answer-' + i, area, i + 1)));
  } else {
    const viewingArea = Object.hasOwn(groups, area);
    content.append(node('h1', 'HSK ' + labelFor(level) + (viewingArea ? ' ' + areas[area][0] : ' 연습')),
      node('p', '영역별 10문항입니다. 연습할 출제 유형을 선택하세요.'));
    for (const [key, items] of Object.entries(groups)) {
      if (viewingArea && key !== area) continue;
      const [heading, types] = areas[key];
      const list = node('ul', undefined, { class: 'type-list' });
      content.append(node('h2', heading), list);
      for (const kind of new Set(items.map(item => item.type))) {
        const li = node('li');
        li.append(link(types[kind], level + '/' + key + '/' + kind),
          node('span', items.filter(item => item.type === kind).length + '문항'));
        list.append(li);
      }
    }
    if (!viewingArea) content.append(node('p', '듣기와 말하기 발문은 기기의 음성을 사용합니다. 말하기 녹음과 작성한 답안은 페이지를 이동하면 초기화됩니다.'),
      node('a', 'HSK 공식 시험 구성', { href: 'https://www.chinesetest.cn/hsk' }));
  }
  if (mobile.matches) menu.open = false;
  content.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

try {
  const response = await fetch('/hsk/bank.json');
  if (!response.ok) throw new Error('Practice unavailable');
  const bank = await response.json();
  mobile.addEventListener('change', ({ matches }) => { menu.open = !matches; });
  addEventListener('hashchange', () => render(bank));
  render(bank);
} catch {
  content.replaceChildren(node('p', '문제를 불러오지 못했습니다. 새로고침해 주세요.', { role: 'status' }));
}
