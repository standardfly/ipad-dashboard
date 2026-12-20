// Safari 도구막대가 보이는 높이(innerHeight)에 body 높이를 맞춘다.
// 구형 Safari는 100vh/100%가 도구막대 뒤 영역까지 포함해
// 화면 아래쪽(지수 카드 하단)이 도구막대에 가려 잘릴 수 있다.
(function () {
  function fit() {
    if (window.innerWidth <= 600) {
      document.body.style.height = '';
      return;
    }
    if (window.innerHeight) {
      document.body.style.height = window.innerHeight + 'px';
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', fit);
  } else {
    fit();
  }
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', function () {
    setTimeout(fit, 50);
    setTimeout(fit, 300);
  });
})();
