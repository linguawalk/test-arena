for (const activity of document.querySelectorAll('[data-listening]')) {
  const status = activity.querySelector('[role="status"]');
  if (!('speechSynthesis' in window) || !('SpeechSynthesisUtterance' in window)) {
    status.textContent = '이 브라우저에서는 음성 합성을 지원하지 않습니다. 스크립트는 펼쳐서 읽을 수 있습니다.';
    continue;
  }

  const play = activity.querySelector('[data-play]');
  const stop = activity.querySelector('[data-stop]');
  play.hidden = false;
  stop.hidden = false;
  stop.disabled = true;
  function restore(message) {
    status.textContent = message;
    play.disabled = false;
    stop.disabled = true;
  }

  play.addEventListener('click', () => {
    const voice = speechSynthesis.getVoices().find(item => item.lang.toLowerCase().startsWith('es'));
    if (!voice) {
      restore('스페인어 음성을 찾을 수 없습니다. 기기에 스페인어 음성을 추가하거나 스크립트를 읽어 보세요.');
      return;
    }
    const script = [...activity.querySelectorAll('[data-script] p')].map(paragraph => paragraph.textContent).join(' ');
    const utterance = new SpeechSynthesisUtterance(script);
    utterance.lang = voice.lang;
    utterance.voice = voice;
    utterance.onend = () => restore('재생이 끝났습니다.');
    utterance.onerror = () => restore('재생이 중단되었습니다.');
    status.textContent = '스페인어 음성을 재생합니다.';
    play.disabled = true;
    stop.disabled = false;
    speechSynthesis.speak(utterance);
  });

  stop.addEventListener('click', () => {
    speechSynthesis.cancel();
    restore('재생을 정지했습니다.');
  });
  window.addEventListener('pagehide', () => speechSynthesis.cancel());
}
