for (const form of document.querySelectorAll('form#practice, form[data-practice]')) {
  const score = form.querySelector('[role=status]');
  const questions = [...form.querySelectorAll('fieldset')];
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    let correct = 0;
    let answered = 0;
    for (const question of questions) {
      const selected = question.querySelector('input:checked');
      const feedback = question.querySelector('.feedback');
      const result = question.querySelector('.result');
      if (selected) {
        answered += 1;
        const isCorrect = selected.value === question.dataset.answer;
        correct += Number(isCorrect);
        result.textContent = isCorrect ? '정답입니다.' : '오답입니다.';
      } else {
        result.textContent = '미응답입니다.';
      }
      if (feedback instanceof HTMLDetailsElement) feedback.open = true;
      else feedback.hidden = false;
    }
    score.textContent = '정답 ' + correct + ' / ' + questions.length + ' · 미응답 ' + (questions.length - answered);
    score.focus();
  });
  form.addEventListener('reset', () => {
    for (const question of questions) {
      const feedback = question.querySelector('.feedback');
      if (feedback instanceof HTMLDetailsElement) feedback.open = false;
      else feedback.hidden = true;
      question.querySelector('.result').textContent = '';
    }
    score.textContent = '';
    form.querySelector('input').focus();
  });
}
