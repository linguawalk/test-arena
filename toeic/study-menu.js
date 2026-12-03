const lessonMenu = document.getElementById('lesson-menu');
const menuToggle = lessonMenu.querySelector('.menu-toggle');
menuToggle.addEventListener('click', () => {
  const expanded = menuToggle.getAttribute('aria-expanded') === 'true';
  menuToggle.setAttribute('aria-expanded', String(!expanded));
  menuToggle.textContent = expanded ? '학습 메뉴 펼치기' : '학습 메뉴 접기';
});
lessonMenu.classList.add('has-menu-toggle');
