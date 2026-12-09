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
