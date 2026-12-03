const players = [...document.querySelectorAll('.lc-set audio')];

for (const player of players) {
  player.addEventListener('play', () => {
    for (const other of players) {
      if (other !== player) other.pause();
    }
  });
}

for (const form of document.querySelectorAll('.lc-form')) {
  const result = form.querySelector('.lc-result');
  const questions = [...form.querySelectorAll('fieldset')];
  form.querySelector('.lc-actions').hidden = false;

  form.addEventListener('submit', event => {
    event.preventDefault();
    const correct = questions.filter(question =>
      question.querySelector('input:checked')?.value === question.dataset.answer);
    result.textContent = `${questions.length}문항 중 ${correct.length}문항 정답입니다.`;
  });

  function clearResult() {
    result.textContent = '';
  }

  form.addEventListener('change', clearResult);
  form.addEventListener('reset', clearResult);
}
