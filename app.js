/* app.js — 页面上的生成器。数据只在内存里，不上传、不保存。 */
(function () {
  'use strict';
  var K = window.CardKit, f = document.getElementById('kit'), $ = function (id) { return document.getElementById(id); };
  var state = K.sample();
  function svcRow(i) {
    return '<div class="row"><label for="s' + i + 'n">服务 ' + (i + 1) + ' 名称</label><input id="s' + i + 'n" data-s="' + i + '" data-k="name">' +
      '<label for="s' + i + 'p">价格</label><input id="s' + i + 'p" data-s="' + i + '" data-k="price">' +
      '<label for="s' + i + 'd">时长</label><input id="s' + i + 'd" data-s="' + i + '" data-k="duration">' +
      '<label for="s' + i + 'x">一句话说明</label><input id="s' + i + 'x" data-s="' + i + '" data-k="desc"></div>';
  }
  function caseRow(i) {
    return '<div class="row"><label for="c' + i + 't">案例 ' + (i + 1) + ' 标题</label><input id="c' + i + 't" data-c="' + i + '" data-k="title">' +
      '<label for="c' + i + 'd">一句话结果</label><input id="c' + i + 'd" data-c="' + i + '" data-k="desc">' +
      '<label for="c' + i + 'l">链接（可空）</label><input id="c' + i + 'l" data-c="' + i + '" data-k="link" type="url"></div>';
  }
  $('k-svcs').innerHTML = [0, 1, 2].map(svcRow).join('');
  $('k-cases').innerHTML = [0, 1].map(caseRow).join('');
  function fill(d) {
    f.elements.layout.value = d.layout; f.elements.ink.value = d.ink; f.elements.bmode.value = d.booking.mode;
    $('k-name').value = d.name; $('k-title').value = d.title; $('k-tagline').value = d.tagline; $('k-city').value = d.city;
    $('k-bemail').value = d.booking.email; $('k-burl').value = d.booking.url; $('k-slots').value = d.booking.slots.join('、'); $('k-bnote').value = d.booking.note;
    $('k-email').value = d.contacts.email; $('k-site').value = d.contacts.site; $('k-phone').value = d.contacts.phone; $('k-wechat').value = d.contacts.wechat;
    $('k-showphone').checked = d.showPhone; $('k-showwechat').checked = d.showWechat; $('k-pageurl').value = d.pageUrl; $('k-noindex').checked = d.noindex; $('k-sample').checked = d.isSample;
    f.querySelectorAll('[data-s]').forEach(function (el) { var s = d.services[+el.dataset.s] || {}; el.value = s[el.dataset.k] || ''; });
    f.querySelectorAll('[data-c]').forEach(function (el) { var c = d.cases[+el.dataset.c] || {}; el.value = c[el.dataset.k] || ''; });
  }
  function read() {
    var svcs = [{}, {}, {}], cases = [{}, {}];
    f.querySelectorAll('[data-s]').forEach(function (el) { svcs[+el.dataset.s][el.dataset.k] = el.value; });
    f.querySelectorAll('[data-c]').forEach(function (el) { cases[+el.dataset.c][el.dataset.k] = el.value; });
    return {
      layout: f.elements.layout.value, ink: f.elements.ink.value, isSample: $('k-sample').checked,
      name: $('k-name').value, title: $('k-title').value, tagline: $('k-tagline').value, city: $('k-city').value,
      services: svcs, cases: cases,
      booking: { mode: f.elements.bmode.value, email: $('k-bemail').value, url: $('k-burl').value, slots: $('k-slots').value.split(/[、,，]/).map(function (s) { return s.trim(); }).filter(Boolean), note: $('k-bnote').value },
      contacts: { email: $('k-email').value, phone: $('k-phone').value, wechat: $('k-wechat').value, site: $('k-site').value },
      showPhone: $('k-showphone').checked, showWechat: $('k-showwechat').checked, pageUrl: $('k-pageurl').value, noindex: $('k-noindex').checked
    };
  }
  var LV = { error: '必须改', warn: '注意', info: '提示' };
  function render() {
    state = read();
    var issues = K.lint(state);
    $('k-lint').innerHTML = issues.length ? issues.map(function (i) { return '<li class="' + i.level + '" data-code="' + i.code + '"><b>' + LV[i.level] + '</b> ' + K.esc(i.msg) + '</li>'; }).join('') : '<li class="ok"><b>通过</b> 没有发现问题</li>';
    $('k-preview').srcdoc = K.page(state);
    var u = state.pageUrl.trim();
    $('k-qr').innerHTML = u ? K.qrSvg(u, 140) : '<p class="meta">填了网址才生成二维码</p>';
    $('k-qrtext').textContent = u || '（空）';
  }
  function dl(name, text, type) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: type })); a.download = name;
    a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000); /* 不挂到页面上，避免留下没有文字的链接 */
  }
  function fname() { return (state.name.trim() || 'card').replace(/[\\/:*?"<>|\s]+/g, '-'); }
  function say(t) { $('k-status').textContent = t; }
  f.addEventListener('input', render); f.addEventListener('change', render);
  $('k-dl-html').onclick = function () { var bad = K.lint(state).filter(function (i) { return i.level === 'error'; }); dl(fname() + '.html', K.page(state), 'text/html;charset=utf-8'); say(bad.length ? '已下载，但还有 ' + bad.length + ' 项「必须改」没处理。' : '已下载 HTML：一个文件，拖到静态托管即可。'); };
  $('k-dl-vcf').onclick = function () { dl(fname() + '.vcf', K.vcard(state), 'text/vcard;charset=utf-8'); say('已下载 vCard。'); };
  $('k-dl-qr').onclick = function () { if (!state.pageUrl.trim()) { say('先填发布后的网址。'); return; } dl(fname() + '-qr.svg', K.qrSvg(state.pageUrl.trim(), 600), 'image/svg+xml'); say('已下载二维码 SVG。'); };
  $('k-copy-mail').onclick = function () { var m = K.mailto(state); (navigator.clipboard ? navigator.clipboard.writeText(m) : Promise.reject()).then(function () { say('已复制邮件预约链接。'); }, function () { say('浏览器不允许复制，链接是：' + m.slice(0, 80) + '…'); }); };
  $('k-reset').onclick = function () { fill(K.sample()); render(); say('已恢复示例。'); };
  fill(state); render();
})();
