"""
static.py —— 内嵌前端静态资源（HTML/CSS/JS）

所有前端代码以 Python 字符串常量存放在此模块中，
由 web_server.py 的 HTTP Handler 直接返回给浏览器。
这样做是为了满足 FR-006「纯标准库、零外部依赖」的约束——
不需要额外的静态文件目录，打包即可用。
"""

INDEX_HTML = """\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GitLab × OAuth2 教学控制台</title>
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<nav class="navbar">
  <div class="nav-brand">GitLab × OAuth2 教学</div>
  <div class="nav-tabs">
    <a href="#/home" class="nav-tab" data-tab="home">首页</a>
    <a href="#/flow" class="nav-tab" data-tab="flow">流程图</a>
    <a href="#/learn" class="nav-tab" data-tab="learn">Learn</a>
    <a href="#/simulate" class="nav-tab" data-tab="simulate">Simulate</a>
    <a href="#/live" class="nav-tab" data-tab="live">Live</a>
  </div>
  <button id="btn-stop-server" class="nav-stop" type="button">停止服务</button>
</nav>
<main id="app" class="container"></main>
<script src="/static/app.js"></script>
</body>
</html>
"""

STYLE_CSS = """\
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif;
  background: #f0f2f5; color: #333; line-height: 1.6;
}

/* 导航栏 */
.navbar {
  background: #1a1a2e; color: #fff; padding: 0 1.5rem;
  display: flex; align-items: center; height: 56px;
  position: sticky; top: 0; z-index: 100;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}
.nav-brand { font-size: 1.1rem; font-weight: 600; margin-right: 2rem; white-space: nowrap; }
.nav-tabs { display: flex; gap: 0.25rem; }
.nav-tab {
  color: rgba(255,255,255,0.7); text-decoration: none; padding: 0.5rem 1rem;
  border-radius: 6px; transition: all 0.2s; font-size: 0.9rem;
}
.nav-tab:hover { background: rgba(255,255,255,0.1); color: #fff; }
.nav-tab.active { background: rgba(255,255,255,0.2); color: #fff; font-weight: 600; }
.nav-stop {
  margin-left: auto; border: 1px solid rgba(255,255,255,0.35); background: transparent;
  color: #fff; border-radius: 6px; padding: 0.45rem 0.75rem; cursor: pointer; font-size: 0.85rem;
}
.nav-stop:hover { background: rgba(255,255,255,0.12); }
.nav-stop:disabled { opacity: 0.65; cursor: default; }

/* 主容器 */
.container { max-width: 960px; margin: 0 auto; padding: 2rem 1.5rem; }

/* 首页卡片 */
.home-title { text-align: center; margin-bottom: 0.5rem; font-size: 1.5rem; }
.home-subtitle { text-align: center; color: #666; margin-bottom: 2rem; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1.5rem; }
.card {
  background: #fff; border-radius: 12px; padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08); transition: transform 0.2s, box-shadow 0.2s;
  cursor: pointer; border: 2px solid transparent;
}
.card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.12); }
.card.card-learn { border-color: #4caf50; }
.card.card-simulate { border-color: #2196f3; }
.card.card-live { border-color: #ff9800; }
.card-badge {
  display: inline-block; font-size: 0.75rem; padding: 2px 8px;
  border-radius: 10px; color: #fff; margin-bottom: 0.75rem;
}
.card-learn .card-badge { background: #4caf50; }
.card-simulate .card-badge { background: #2196f3; }
.card-live .card-badge { background: #ff9800; }
.card h3 { margin-bottom: 0.5rem; font-size: 1.1rem; }
.card p { color: #666; font-size: 0.9rem; }

/* OAuth2 流程图 */
.flow-hero {
  background: #fff; border-radius: 8px; padding: 1.5rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06); margin-bottom: 1.25rem;
}
.flow-title { font-size: 1.4rem; margin-bottom: 0.35rem; }
.flow-subtitle { color: #666; font-size: 0.95rem; }
.flow-diagram {
  background: #fff; border-radius: 8px; padding: 1.25rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06); overflow-x: auto;
}
.flow-lanes {
  display: grid; grid-template-columns: repeat(3, minmax(170px, 1fr));
  gap: 1rem; min-width: 640px; margin-bottom: 1rem;
}
.flow-lane {
  border: 1px solid #e0e0e0; border-radius: 8px; padding: 1rem;
  background: #fafafa; min-height: 120px;
}
.flow-lane strong { display: block; font-size: 1.05rem; margin-bottom: 0.25rem; }
.flow-lane span { color: #666; font-size: 0.85rem; }
.flow-steps {
  display: grid; grid-template-columns: 42px minmax(180px, 1fr) 62px minmax(180px, 1fr);
  gap: 0.75rem; align-items: center; min-width: 640px;
}
.flow-step-num {
  width: 34px; height: 34px; border-radius: 50%; display: flex;
  align-items: center; justify-content: center; background: #2196f3;
  color: #fff; font-weight: 700; font-size: 0.9rem;
}
.flow-box {
  border: 1px solid #d6e8f8; background: #f5fbff; border-radius: 8px;
  padding: 0.8rem 0.9rem; min-height: 68px;
}
.flow-box strong { display: block; margin-bottom: 0.2rem; }
.flow-box span { color: #555; font-size: 0.85rem; }
.flow-arrow { text-align: center; color: #1565c0; font-weight: 700; }
.flow-note {
  margin-top: 1rem; padding: 0.9rem 1rem; border-radius: 8px;
  background: #fff8e1; border: 1px solid #ffe0a3; color: #5f4700;
  font-size: 0.9rem;
}
.flow-legend {
  margin-top: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.75rem;
}
.flow-legend-item {
  background: #f5f5f5; border-radius: 8px; padding: 0.75rem 0.9rem;
  font-size: 0.88rem; color: #444;
}

/* Learn 模式 */
.learn-section { margin-bottom: 1rem; }
.learn-section details {
  background: #fff; border-radius: 8px; overflow: hidden;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.learn-section summary {
  padding: 1rem 1.5rem; cursor: pointer; font-weight: 600;
  list-style: none; display: flex; align-items: center; gap: 0.5rem;
}
.learn-section summary::before { content: "▶"; font-size: 0.7rem; transition: transform 0.2s; }
.learn-section details[open] summary::before { transform: rotate(90deg); }
.learn-section .section-content {
  padding: 0 1.5rem 1.5rem; white-space: pre-wrap; font-size: 0.9rem;
  line-height: 1.8; color: #444; border-top: 1px solid #eee;
}

/* Simulate 模式 */
.sim-controls { display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.btn {
  padding: 0.6rem 1.2rem; border: none; border-radius: 6px;
  cursor: pointer; font-size: 0.9rem; font-weight: 500; transition: opacity 0.2s;
}
.btn:hover { opacity: 0.85; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-primary { background: #2196f3; color: #fff; }
.btn-secondary { background: #607d8b; color: #fff; }
.btn-success { background: #4caf50; color: #fff; }
.btn-warning { background: #ff9800; color: #fff; }
.btn-danger { background: #e53935; color: #fff; }

/* 令牌生命周期面板 */
.token-panel {
  background: #f3f8ff; border: 1px solid #cfe0f5; border-radius: 10px;
  padding: 1.1rem 1.25rem; margin: 1rem 0;
}
.token-panel-title { margin-bottom: 0.75rem; font-size: 1rem; color: #1565c0; }
.token-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.6rem; margin-bottom: 1rem;
}
.token-field {
  background: #fff; border: 1px solid #e3eefb; border-radius: 8px;
  padding: 0.55rem 0.75rem; display: flex; flex-direction: column; gap: 0.15rem;
}
.token-label { font-size: 0.75rem; color: #888; }
.token-value { font-size: 0.9rem; color: #222; font-weight: 600; word-break: break-all; }
.token-value.token-expired { color: #e53935; }
.token-actions { display: flex; gap: 0.6rem; flex-wrap: wrap; align-items: center; margin-bottom: 0.5rem; }
.token-revoked-tag {
  color: #c62828; font-size: 0.85rem; font-weight: 600;
  background: #ffebee; padding: 0.3rem 0.7rem; border-radius: 6px;
}
.token-hint {
  font-size: 0.82rem; color: #5f4700; background: #fff8e1;
  border: 1px solid #ffe0a3; border-radius: 8px; padding: 0.7rem 0.85rem; margin-top: 0.5rem;
}

/* 直接配 Token vs OAuth2 对比表 */
.compare-wrap {
  background: #fff; border: 1px solid #eee; border-radius: 10px;
  padding: 1.1rem 1.25rem; margin: 1rem 0;
}
.compare-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.compare-table th, .compare-table td {
  text-align: left; padding: 0.55rem 0.7rem; border-bottom: 1px solid #eee; vertical-align: top;
}
.compare-table th { background: #f5f5f5; font-weight: 600; }
.compare-table td:nth-child(2) { color: #a1451f; }
.compare-table td:nth-child(3) { color: #1b7a3d; }

/* Live 多用户控制台 */
.app-card {
  background: #1a1a2e; color: #fff; border-radius: 12px;
  padding: 1.1rem 1.25rem; margin-bottom: 1rem;
}
.app-card-badge { font-size: 0.95rem; font-weight: 600; color: #ffd54f; }
.app-card .token-field { background: rgba(255,255,255,0.06); border-color: rgba(255,255,255,0.12); }
.app-card .token-label { color: #b9c2d0; }
.app-card .token-value { color: #fff; }
.live-actions { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-bottom: 0.75rem; }
.btn-sm { padding: 0.4rem 0.8rem; font-size: 0.82rem; }
.info-box {
  background: #e3f2fd; border: 1px solid #90caf9; color: #0d47a1;
  border-radius: 8px; padding: 0.75rem 0.9rem; margin-bottom: 0.75rem; font-size: 0.88rem;
}
.users-head { margin: 1.25rem 0 0.5rem; }
.users-head h3 { font-size: 1.1rem; }
.empty-users {
  background: #fff; border: 1px dashed #cfd8dc; border-radius: 10px;
  padding: 1.5rem; color: #78909c; text-align: center; font-size: 0.9rem;
}
.user-card {
  background: #fff; border: 1px solid #e0e0e0; border-left: 4px solid #4caf50;
  border-radius: 10px; padding: 1rem 1.1rem; margin-bottom: 0.85rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.user-card.pending { border-left-color: #ffb300; opacity: 0.95; }
.user-card.revoked { border-left-color: #e53935; background: #fff5f5; }
.user-card-head { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.6rem; flex-wrap: wrap; }
.user-avatar { font-size: 1.2rem; }
.user-name { font-weight: 700; font-size: 1rem; }
.user-login { color: #789; font-size: 0.85rem; }
.user-status { font-size: 0.78rem; padding: 2px 8px; border-radius: 10px; }
.user-status.ok { background: #e8f5e9; color: #2e7d32; }
.user-status.waiting { background: #fff8e1; color: #8d6e00; }
.user-status.revoked-tag { background: #ffebee; color: #c62828; }
.user-card .token-grid { margin-bottom: 0.6rem; }
.user-op-result:not(:empty) { margin-top: 0.5rem; }
.user-detail:not(:empty) {
  margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px dashed #e0e0e0;
}
.user-detail h4 { margin: 0.8rem 0 0.4rem; font-size: 0.9rem; }
.user-detail table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.user-detail th, .user-detail td { text-align: left; padding: 0.4rem 0.5rem; border-bottom: 1px solid #eee; }
.user-detail th { background: #f5f5f5; }
.demo-actions { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.75rem; }
.demo-result:not(:empty) { margin-top: 0.6rem; }

.step-card {
  background: #fff; border-radius: 8px; padding: 1.25rem;
  margin-bottom: 1rem; box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  border-left: 4px solid #2196f3; animation: fadeIn 0.3s ease;
}
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.step-card .step-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.75rem; }
.step-card .step-num { background: #2196f3; color: #fff; width: 28px; height: 28px;
  border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 0.8rem; font-weight: 600; }
.step-card .step-actor { font-size: 0.8rem; background: #e3f2fd; color: #1565c0; padding: 2px 8px; border-radius: 4px; }
.step-card .step-title { font-weight: 600; }
.step-card pre {
  background: #1e1e1e; color: #d4d4d4; padding: 1rem; border-radius: 6px;
  overflow-x: auto; font-size: 0.82rem; margin: 0.5rem 0; line-height: 1.5;
}
.step-card .explanation { background: #f5f5f5; padding: 0.75rem 1rem; border-radius: 6px;
  font-size: 0.85rem; color: #555; margin-top: 0.5rem; }

.sim-summary {
  background: #e8f5e9; border: 1px solid #a5d6a7; border-radius: 8px;
  padding: 1.25rem; margin-top: 1rem; white-space: pre-wrap; font-size: 0.9rem;
}

/* Live 模式 */
.live-form { background: #fff; border-radius: 8px; padding: 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; font-weight: 500; margin-bottom: 0.25rem; font-size: 0.9rem; }
.form-group input {
  width: 100%; padding: 0.5rem 0.75rem; border: 1px solid #ddd;
  border-radius: 6px; font-size: 0.9rem;
}
.form-group input:focus { outline: none; border-color: #2196f3; box-shadow: 0 0 0 2px rgba(33,150,243,0.15); }
.form-group small { color: #888; font-size: 0.8rem; }

.live-status { padding: 1rem; border-radius: 8px; margin-bottom: 1rem; }
.live-status.configured { background: #e8f5e9; border: 1px solid #a5d6a7; }
.live-status.not-configured { background: #fff3e0; border: 1px solid #ffcc80; }

.live-result { background: #fff; border-radius: 8px; padding: 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.live-result h3 { margin-bottom: 1rem; }
.live-result table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.live-result th, .live-result td { text-align: left; padding: 0.5rem; border-bottom: 1px solid #eee; }
.live-result th { background: #f5f5f5; font-weight: 600; }

.error-box {
  background: #ffebee; border: 1px solid #ef9a9a; border-radius: 8px;
  padding: 1rem; color: #c62828; margin-top: 1rem;
}
.error-box .suggestion { color: #555; margin-top: 0.5rem; font-size: 0.85rem; }

.loading { text-align: center; padding: 2rem; color: #888; }

/* 响应式 */
@media (max-width: 600px) {
  .navbar { flex-direction: column; height: auto; padding: 0.75rem; }
  .nav-tabs { margin-top: 0.5rem; flex-wrap: wrap; justify-content: center; }
  .nav-stop { margin-left: 0; margin-top: 0.5rem; }
  .container { padding: 1rem; }
}
"""

APP_JS = """\
(function() {
'use strict';

const app = document.getElementById('app');

// --- API 辅助 ---
function fetchAPI(url, opts) {
  return fetch(url, opts).then(function(r) {
    if (!r.ok && r.headers.get('content-type')?.includes('json')) {
      return r.json().then(function(d) { throw d; });
    }
    return r.json();
  });
}

function bindStopServer() {
  var btn = document.getElementById('btn-stop-server');
  if (!btn) return;
  btn.onclick = function() {
    btn.disabled = true;
    btn.textContent = '停止中...';
    fetchAPI('/api/server/shutdown', { method: 'POST' }).then(function(data) {
      app.innerHTML = '<section class="panel"><h2>服务已停止</h2><p>' +
        escapeHtml(data.message || '本地服务正在停止，可以关闭这个页面。') + '</p></section>';
      btn.textContent = '已停止';
    }).catch(function() {
      app.innerHTML = '<section class="panel"><h2>服务停止请求已发送</h2><p>如果页面不再响应，说明本地服务已经退出。</p></section>';
      btn.textContent = '已停止';
    });
  };
}

// --- 路由 ---
function getRoute() {
  var hash = location.hash || '#/home';
  return hash.replace('#/', '') || 'home';
}

function navigate(route) {
  location.hash = '#/' + route;
}

function updateNav() {
  var route = getRoute();
  document.querySelectorAll('.nav-tab').forEach(function(t) {
    t.classList.toggle('active', t.dataset.tab === route);
  });
}

// --- 首页视图 ---
function renderHome() {
  app.innerHTML =
    '<h2 class=\"home-title\">GitLab × OAuth2 教学控制台</h2>' +
    '<p class=\"home-subtitle\">推荐学习顺序：Learn → 流程图 → Simulate → Live</p>' +
    '<div class=\"cards\">' +
      '<div class=\"card card-learn\" onclick=\"location.hash=\\'#/learn\\'\">' +
        '<span class=\"card-badge\">① 推荐先学</span>' +
        '<h3>Learn — 概念讲解</h3>' +
        '<p>纯文字讲清 OAuth2 核心概念与 GitLab 角色。离线，不联网。</p>' +
      '</div>' +
      '<div class="card card-simulate" onclick="location.hash=\\'#/flow\\'">' +
        '<span class="card-badge">② 一眼看懂</span>' +
        '<h3>流程图 — U / C / G</h3>' +
        '<p>把用户、第三方平台、GitLab 之间的 code 与 token 流向画出来。</p>' +
      '</div>' +
      '<div class=\"card card-simulate\" onclick=\"location.hash=\\'#/simulate\\'\">' +
        '<span class=\"card-badge\">③ 看流程</span>' +
        '<h3>Simulate — 模拟流程</h3>' +
        '<p>在内存里跑完整授权码流程，逐步看请求/响应。无需凭证。</p>' +
      '</div>' +
      '<div class=\"card card-live\" onclick=\"location.hash=\\'#/live\\'\">' +
        '<span class=\"card-badge\">④ 实战</span>' +
        '<h3>Live — 真实对接</h3>' +
        '<p>连接真实 GitLab，走一遍完整 OAuth2 授权码流程。需配凭证。</p>' +
      '</div>' +
    '</div>';
}


// --- 流程图视图 ---
function renderFlow() {
  app.innerHTML =
    '<div class="flow-hero">' +
      '<h2 class="flow-title">OAuth2 授权码流程图</h2>' +
      '<p class="flow-subtitle">C 把 U 送去 G 登录 → G 发 code 回 C → C 用 code 私下换 token → C 拿 token 取数据。</p>' +
    '</div>' +
    '<div class="flow-diagram">' +
      '<div class="flow-lanes">' +
        '<div class="flow-lane"><strong>U：用户</strong><span>真正拥有 GitLab 数据的人，只在 GitLab 登录和授权。</span></div>' +
        '<div class="flow-lane"><strong>C：第三方平台</strong><span>想代表用户访问数据，但不能拿用户密码。</span></div>' +
        '<div class="flow-lane"><strong>G：GitLab</strong><span>负责登录授权、发 code、换 token、保护 API 数据。</span></div>' +
      '</div>' +
      '<div class="flow-steps">' +
        '<div class="flow-step-num">1</div>' +
        '<div class="flow-box"><strong>C → U</strong><span>C 生成授权链接，让浏览器跳到 GitLab。</span></div>' +
        '<div class="flow-arrow">→</div>' +
        '<div class="flow-box"><strong>U → G</strong><span>用户在 GitLab 登录，并同意授权给 C。</span></div>' +
        '<div class="flow-step-num">2</div>' +
        '<div class="flow-box"><strong>G → C</strong><span>GitLab 通过 redirect_uri 把一次性 code 发回 C。</span></div>' +
        '<div class="flow-arrow">←</div>' +
        '<div class="flow-box"><strong>浏览器回调</strong><span>地址类似 /callback?code=xxx&state=yyy。</span></div>' +
        '<div class="flow-step-num">3</div>' +
        '<div class="flow-box"><strong>C → G</strong><span>C 在后端用 code + client_secret 私下换 token。</span></div>' +
        '<div class="flow-arrow">⇄</div>' +
        '<div class="flow-box"><strong>G → C</strong><span>GitLab 校验通过后返回 access_token。</span></div>' +
        '<div class="flow-step-num">4</div>' +
        '<div class="flow-box"><strong>C → G API</strong><span>C 带 Bearer token 调 GitLab API。</span></div>' +
        '<div class="flow-arrow">⇄</div>' +
        '<div class="flow-box"><strong>G → C</strong><span>GitLab 返回用户授权范围内的项目、仓库、commit 等数据。</span></div>' +
      '</div>' +
      '<div class="flow-note"><strong>关键点：</strong>用户密码不会给 C；code 只能用一次；token 应保存在 C 的后端，不应该暴露在前端页面里。</div>' +
      '<div class="flow-legend">' +
        '<div class="flow-legend-item"><strong>code</strong><br>短期、一次性的换票凭证。</div>' +
        '<div class="flow-legend-item"><strong>access_token</strong><br>C 调 GitLab API 时使用的访问令牌。</div>' +
        '<div class="flow-legend-item"><strong>state</strong><br>C 用来防止回调被伪造或串号。</div>' +
      '</div>' +
    '</div>';
}

// --- Learn 视图 ---
function renderLearn() {
  app.innerHTML = '<div class=\"loading\">加载概念讲解内容...</div>';
  fetchAPI('/api/learn').then(function(data) {
    if (!data.sections || data.sections.length === 0) {
      app.innerHTML = '<p>暂无内容</p>';
      return;
    }
    var html = '<h2 style=\"margin-bottom:1rem\">OAuth2 概念讲解</h2>';
    data.sections.forEach(function(s, i) {
      html += '<div class=\"learn-section\"><details' + (i === 0 ? ' open' : '') + '>' +
        '<summary>' + escapeHtml(s.title) + '</summary>' +
        '<div class=\"section-content\">' + escapeHtml(s.content) + '</div>' +
        '</details></div>';
    });
    app.innerHTML = html;
  }).catch(function(e) {
    app.innerHTML = '<div class=\"error-box\">加载失败: ' + escapeHtml(e.error || String(e)) + '</div>';
  });
}

// --- Simulate 视图 ---
var simState = { sessionId: null, steps: [], running: false };

function renderSimulate() {
  simState = { sessionId: null, steps: [], running: false };
  app.innerHTML =
    '<h2 style=\"margin-bottom:1rem\">OAuth2 授权码流程 · 模拟</h2>' +
    '<p style=\"margin-bottom:1rem;color:#666\">在内存中模拟完整流程，无需联网或凭证。</p>' +
    '<div class=\"sim-controls\">' +
      '<button class=\"btn btn-primary\" id=\"btn-step\">开始分步</button>' +
      '<button class=\"btn btn-secondary\" id=\"btn-all\">一口气跑完</button>' +
    '</div>' +
    '<div id=\"sim-steps\"></div>' +
    '<div id=\"sim-summary\"></div>';

  document.getElementById('btn-step').onclick = startStepMode;
  document.getElementById('btn-all').onclick = startAllMode;
}

function startStepMode() {
  var btnStep = document.getElementById('btn-step');
  var btnAll = document.getElementById('btn-all');
  btnAll.disabled = true;
  btnStep.textContent = '下一步';
  btnStep.onclick = doNextStep;
  document.getElementById('sim-steps').innerHTML = '';
  document.getElementById('sim-summary').innerHTML = '';

  fetchAPI('/api/simulate/start', { method: 'POST' }).then(function(data) {
    simState.sessionId = data.session_id;
    simState.steps = [];
    doNextStep();
  }).catch(function(e) {
    app.innerHTML = '<div class=\"error-box\">启动失败: ' + escapeHtml(e.error || String(e)) + '</div>';
  });
}

function doNextStep() {
  var btnStep = document.getElementById('btn-step');
  if (!simState.sessionId) return;
  btnStep.disabled = true;
  fetchAPI('/api/simulate/step', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: simState.sessionId })
  }).then(function(data) {
    simState.steps.push(data);
    appendStepCard(data);
    if (data.done) {
      btnStep.textContent = '已完成';
      if (data.summary) {
        document.getElementById('sim-summary').innerHTML =
          '<div class=\"sim-summary\"><strong>流程摘要</strong>\\n' + escapeHtml(data.summary) + '</div>';
      }
      addRestartBtn();
    } else {
      btnStep.disabled = false;
    }
  }).catch(function(e) {
    btnStep.disabled = false;
    appendError('步骤执行失败: ' + (e.error || String(e)));
  });
}

function startAllMode() {
  var btnStep = document.getElementById('btn-step');
  var btnAll = document.getElementById('btn-all');
  btnStep.disabled = true;
  btnAll.disabled = true;
  btnAll.textContent = '加载中...';
  document.getElementById('sim-steps').innerHTML = '';
  document.getElementById('sim-summary').innerHTML = '';

  fetchAPI('/api/simulate/all', { method: 'POST' }).then(function(data) {
    simState.sessionId = data.session_id;
    simState.steps = data.steps || [];
    var container = document.getElementById('sim-steps');
    var idx = 0;
    var timer = setInterval(function() {
      if (idx >= simState.steps.length) {
        clearInterval(timer);
        if (data.summary) {
          document.getElementById('sim-summary').innerHTML =
            '<div class=\"sim-summary\"><strong>流程摘要</strong>\\n' + escapeHtml(data.summary) + '</div>';
        }
        addRestartBtn();
        return;
      }
      appendStepCard(simState.steps[idx]);
      idx++;
    }, 600);
  }).catch(function(e) {
    btnAll.disabled = false;
    btnAll.textContent = '一口气跑完';
    btnStep.disabled = false;
    appendError('执行失败: ' + (e.error || String(e)));
  });
}

function appendStepCard(step) {
  var container = document.getElementById('sim-steps');
  var html = '<div class=\"step-card\"><div class=\"step-header\">' +
    '<span class=\"step-num\">' + step.step + '</span>' +
    '<span class=\"step-actor\">' + escapeHtml(step.actor) + '</span>' +
    '<span class=\"step-title\">' + escapeHtml(step.title) + '</span></div>';
  if (step.request) html += '<pre>' + escapeHtml(step.request) + '</pre>';
  if (step.response) html += '<pre>' + escapeHtml(step.response) + '</pre>';
  if (step.explanation) html += '<div class=\"explanation\">' + escapeHtml(step.explanation) + '</div>';
  html += '</div>';
  container.insertAdjacentHTML('beforeend', html);
  // 滚动到最新步骤
  container.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function addRestartBtn() {
  var controls = document.querySelector('.sim-controls');
  if (controls && !document.getElementById('btn-restart')) {
    controls.insertAdjacentHTML('beforeend',
      '<button class=\"btn btn-success\" id=\"btn-restart\">重新开始</button>');
    document.getElementById('btn-restart').onclick = renderSimulate;
  }
}

function appendError(msg) {
  var container = document.getElementById('sim-steps');
  container.insertAdjacentHTML('beforeend', '<div class=\"error-box\">' + escapeHtml(msg) + '</div>');
}

// --- Live 视图 ---
function renderLive() {
  stopLivePolling();
  app.innerHTML = '<div class=\"loading\">检查凭证配置...</div>';
  fetchAPI('/api/live/status').then(function(data) {
    if (data.configured) {
      renderLiveReady(data);
    } else {
      renderLiveForm(data);
    }
  }).catch(function(e) {
    app.innerHTML = '<div class=\"error-box\">检查状态失败: ' + escapeHtml(e.error || String(e)) + '</div>';
  });
}

function renderLiveForm(statusData) {
  app.innerHTML =
    '<h2 style=\"margin-bottom:1rem\">Live — 连接真实 GitLab</h2>' +
    '<div class=\"live-status not-configured\">' +
      '<strong>⚠️ 尚未配置凭证</strong><p>请填写 GitLab OAuth 应用信息：</p></div>' +
    '<div class=\"live-form\">' +
      '<div class=\"form-group\"><label>GitLab 地址</label>' +
        '<input id=\"f-url\" type=\"url\" placeholder=\"http://gitlab.example.com\" value=\"' +
        escapeHtml(statusData.base_url || '') + '\"><small>末尾不带斜杠</small></div>' +
      '<div class=\"form-group\"><label>Client ID (Application ID)</label>' +
        '<input id=\"f-id\" type=\"text\" placeholder=\"你的 Application ID\"></div>' +
      '<div class=\"form-group\"><label>Client Secret</label>' +
        '<input id=\"f-secret\" type=\"password\" placeholder=\"对应的 Secret\"></div>' +
      '<div class=\"form-group\"><label>Redirect URI</label>' +
        '<input id=\"f-redirect\" type=\"url\" value=\"' +
        escapeHtml(statusData.redirect_uri || 'http://localhost:5173/callback') + '\"></div>' +
      '<div class=\"form-group\"><label>Scope</label>' +
        '<input id=\"f-scope\" type=\"text\" value=\"api read_user read_repository write_repository\">' +
        '<small>需要在 GitLab OAuth 应用里勾选 api、read_user、read_repository、write_repository</small></div>' +
      '<button class=\"btn btn-primary\" id=\"btn-save-config\">保存配置并继续</button>' +
    '</div>';

  document.getElementById('btn-save-config').onclick = function() {
    var payload = {
      base_url: document.getElementById('f-url').value.replace(/\\/$/, ''),
      client_id: document.getElementById('f-id').value,
      client_secret: document.getElementById('f-secret').value,
      redirect_uri: document.getElementById('f-redirect').value,
      scope: document.getElementById('f-scope').value
    };
    fetchAPI('/api/live/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function() { renderLive(); })
    .catch(function(e) {
      alert('保存失败: ' + (e.error || String(e)));
    });
  };
}

// ===========================================================================
// Live 多用户控制台
// 核心理念：一个「应用」(client_id) 下，很多个「用户」各自授权、各自持有独立令牌。
// 这才是 OAuth2 相对「直接配一个 Token」的真正价值所在。
// ===========================================================================

var liveUserPolling = null;      // 轮询用户列表（用来捕获新授权用户回调完成）
var liveCountdownTimer = null;   // 统一的令牌过期倒计时
var expandedSessions = {};       // session_id -> true，记录哪些用户卡片展开了详情

function renderLiveReady(statusData) {
  app.innerHTML =
    '<h2 style=\"margin-bottom:0.5rem\">Live — 一个应用，多个用户（OAuth2 多用户演示）</h2>' +
    '<p style=\"color:#666;margin-bottom:1rem\">下面这张卡片是<strong>应用身份</strong>：全公司只注册这一个，' +
    '由平台管理员生成。每点一次「添加用户授权」，就模拟<strong>又一个用户</strong>用自己的 GitLab 账号来授权，' +
    '你会看到他们各自拿到<strong>互不相同的令牌</strong>。</p>' +
    // 应用身份卡（唯一，全体用户共享）
    '<div class=\"app-card\">' +
      '<div class=\"app-card-badge\">🏢 应用身份（Application）· 全局唯一 · 管理员注册一次</div>' +
      '<div class=\"token-grid\" style=\"margin-top:0.6rem\">' +
        appField('GitLab 地址', statusData.base_url || '—') +
        appField('client_id', statusData.client_id || '—') +
        appField('scope（可申请的权限）', statusData.scope || '—') +
        appField('redirect_uri', statusData.redirect_uri || '—') +
      '</div>' +
    '</div>' +
    '<div class=\"live-actions\">' +
      '<button class=\"btn btn-warning\" id=\"btn-add-user\">➕ 添加一个用户授权</button>' +
      '<button class=\"btn btn-secondary\" id=\"btn-reconfig\">重新配置应用</button>' +
    '</div>' +
    '<div id=\"add-user-hint\"></div>' +
    // 用户列表
    '<div class=\"users-head\"><h3 id=\"users-title\">已授权用户（0）</h3></div>' +
    '<div id=\"user-list\"><div class=\"loading\">加载用户列表...</div></div>' +
    // 概念对比表
    renderTokenVsOauthCompare();

  document.getElementById('btn-add-user').onclick = doAddUserAuthorize;
  document.getElementById('btn-reconfig').onclick = function() {
    stopLivePolling();
    fetchAPI('/api/live/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reset: true })
    }).then(function() { renderLive(); });
  };

  refreshUserList();
  startLivePolling();
  startLiveCountdown();
}

function appField(label, value) {
  return '<div class=\"token-field\"><span class=\"token-label\">' + escapeHtml(label) +
    '</span><span class=\"token-value\">' + escapeHtml(value) + '</span></div>';
}

// 令牌字段小方块（用户卡片里展示单条令牌信息）
function tokenField(label, value) {
  return '<div class=\"token-field\"><span class=\"token-label\">' + escapeHtml(label) +
    '</span><span class=\"token-value\">' + escapeHtml(value) + '</span></div>';
}

function stopLivePolling() {
  if (liveUserPolling) { clearInterval(liveUserPolling); liveUserPolling = null; }
  if (liveCountdownTimer) { clearInterval(liveCountdownTimer); liveCountdownTimer = null; }
}

function startLivePolling() {
  if (liveUserPolling) clearInterval(liveUserPolling);
  liveUserPolling = setInterval(refreshUserList, 2500);
}

// --- 新增一个用户授权：开新窗口去 GitLab，让「这一个用户」登录同意 ---
function doAddUserAuthorize() {
  var btn = document.getElementById('btn-add-user');
  var hint = document.getElementById('add-user-hint');
  btn.disabled = true; btn.textContent = '请求授权 URL...';
  fetchAPI('/api/live/authorize', { method: 'POST' }).then(function(data) {
    if (data.authorize_url) {
      window.open(data.authorize_url, '_blank');
      hint.innerHTML = '<div class=\"info-box\">已为<strong>新用户</strong>打开 GitLab 授权页（新窗口）。' +
        '请在那边登录并点「同意授权」——可以换个 GitLab 账号登录，模拟「另一个用户」。' +
        '完成后这个用户会自动出现在下面的列表里。</div>';
      // 列表轮询会自动把新授权的用户显示出来
      setTimeout(refreshUserList, 1500);
    }
  }).catch(function(e) {
    hint.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  }).finally(function() {
    btn.disabled = false; btn.textContent = '➕ 添加一个用户授权';
  });
}

// --- 拉取并渲染用户列表 ---
function refreshUserList() {
  if (getRoute() !== 'live') { stopLivePolling(); return; }
  fetchAPI('/api/live/users').then(function(data) {
    renderUserList(data);
  }).catch(function() { /* 轮询失败静默 */ });
}

function renderUserList(data) {
  var listEl = document.getElementById('user-list');
  var titleEl = document.getElementById('users-title');
  if (!listEl) return;
  var users = data.users || [];
  if (titleEl) {
    titleEl.textContent = '已授权用户（' + (data.authorized_count || 0) + '）' +
      (users.length > (data.authorized_count || 0) ? ' · 等待中 ' + (users.length - (data.authorized_count || 0)) : '');
  }
  if (!users.length) {
    listEl.innerHTML = '<div class=\"empty-users\">还没有任何用户授权。点上面的「➕ 添加一个用户授权」，' +
      '走一遍 GitLab 登录同意，就会在这里出现第一个用户。想体会「多用户」就多加几个（可用不同 GitLab 账号）。</div>';
    return;
  }
  var html = '';
  users.forEach(function(u, i) { html += renderUserCard(u, i + 1); });
  listEl.innerHTML = html;
  bindUserCardButtons();
  // 列表重建后，把之前展开的用户详情重新加载回来
  Object.keys(expandedSessions).forEach(function(sid) {
    if (expandedSessions[sid]) loadUserDetail(sid);
  });
}

function renderUserCard(u, idx) {
  var sid = u.session_id;
  if (u.status !== 'success') {
    var label = u.status === 'error' ? ('❌ 授权失败：' + escapeHtml(u.error || '')) : '⏳ 等待该用户在 GitLab 完成登录同意...';
    return '<div class=\"user-card pending\" data-sid=\"' + sid + '\">' +
      '<div class=\"user-card-head\"><span class=\"user-avatar\">👤</span>' +
      '<span class=\"user-name\">用户 #' + idx + '</span>' +
      '<span class=\"user-status waiting\">' + label + '</span>' +
      '<button class=\"btn btn-secondary btn-sm js-forget\" data-sid=\"' + sid + '\">移除</button></div></div>';
  }
  var revokedCls = u.revoked ? ' revoked' : '';
  var html = '<div class=\"user-card' + revokedCls + '\" data-sid=\"' + sid + '\">';
  html += '<div class=\"user-card-head\">' +
    '<span class=\"user-avatar\">👤</span>' +
    '<span class=\"user-name\">' + escapeHtml(u.name || u.username || ('用户 #' + idx)) + '</span>' +
    (u.username ? '<span class=\"user-login\">@' + escapeHtml(u.username) + '</span>' : '') +
    (u.revoked ? '<span class=\"user-status revoked-tag\">已撤销</span>' : '<span class=\"user-status ok\">已授权</span>');
  html += '</div>';
  // 该用户独有的令牌信息
  html += '<div class=\"token-grid\">';
  html += tokenField('access_token（脱敏）', u.token_masked || '—');
  html += tokenField('refresh_token（脱敏）', u.refresh_token_masked || '（无）');
  html += tokenField('scope', u.scope || '—');
  html += '<div class=\"token-field\"><span class=\"token-label\">距离过期</span>' +
    '<span class=\"token-value js-countdown\" data-obtained=\"' + (u.obtained_at || '') +
    '\" data-expires=\"' + (u.expires_in || '') + '\">计算中...</span></div>';
  html += tokenField('已静默刷新', String(u.refresh_count || 0) + ' 次');
  html += tokenField('可见项目数', String(u.project_count || 0));
  html += '</div>';
  // 该用户独有的操作按钮（都带 session_id，互不影响）
  html += '<div class=\"token-actions\">';
  if (u.can_refresh) {
    html += '<button class=\"btn btn-primary btn-sm js-refresh\" data-sid=\"' + sid + '\">🔄 换新令牌</button>';
  }
  if (u.can_revoke) {
    html += '<button class=\"btn btn-danger btn-sm js-revoke\" data-sid=\"' + sid + '\">🚫 撤销此用户令牌</button>';
  }
  html += '<button class=\"btn btn-secondary btn-sm js-detail\" data-sid=\"' + sid + '\">' +
    (expandedSessions[sid] ? '收起数据/演示' : '📂 展开数据/演示') + '</button>';
  html += '<button class=\"btn btn-secondary btn-sm js-forget\" data-sid=\"' + sid + '\">移除</button>';
  html += '</div>';
  html += '<div class=\"user-op-result\" id=\"op-' + sid + '\"></div>';
  html += '<div class=\"user-detail\" id=\"detail-' + sid + '\"></div>';
  html += '</div>';
  return html;
}

function bindUserCardButtons() {
  document.querySelectorAll('.js-refresh').forEach(function(b) {
    b.onclick = function() { runRefreshToken(b.dataset.sid); };
  });
  document.querySelectorAll('.js-revoke').forEach(function(b) {
    b.onclick = function() { runRevokeToken(b.dataset.sid); };
  });
  document.querySelectorAll('.js-detail').forEach(function(b) {
    b.onclick = function() { toggleUserDetail(b.dataset.sid); };
  });
  document.querySelectorAll('.js-forget').forEach(function(b) {
    b.onclick = function() { forgetUser(b.dataset.sid); };
  });
}

function postWithSession(url, sid) {
  return fetchAPI(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sid })
  });
}

function runRefreshToken(sid) {
  var box = document.getElementById('op-' + sid);
  if (box) box.innerHTML = '<div class=\"suggestion\">刷新中...</div>';
  postWithSession('/api/live/refresh-token', sid).then(function(data) {
    if (box) box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '刷新完成') + '</div>';
    refreshUserList();
  }).catch(function(e) {
    if (box) box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  });
}

function runRevokeToken(sid) {
  var box = document.getElementById('op-' + sid);
  if (box) box.innerHTML = '<div class=\"suggestion\">撤销中...</div>';
  postWithSession('/api/live/revoke-token', sid).then(function(data) {
    if (box) box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '撤销完成') +
      '<br><small>注意：其他用户的令牌完全不受影响，这就是「按用户精确吊销」。</small></div>';
    refreshUserList();
  }).catch(function(e) {
    if (box) box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  });
}

function forgetUser(sid) {
  expandedSessions[sid] = false;
  postWithSession('/api/live/forget-user', sid).then(function() { refreshUserList(); });
}

function toggleUserDetail(sid) {
  expandedSessions[sid] = !expandedSessions[sid];
  var box = document.getElementById('detail-' + sid);
  if (!expandedSessions[sid]) {
    if (box) box.innerHTML = '';
    var b = document.querySelector('.js-detail[data-sid=\"' + sid + '\"]');
    if (b) b.textContent = '📂 展开数据/演示';
    return;
  }
  var btn = document.querySelector('.js-detail[data-sid=\"' + sid + '\"]');
  if (btn) btn.textContent = '收起数据/演示';
  loadUserDetail(sid);
}

// --- 加载单个用户的完整数据 + 写操作演示按钮 ---
function loadUserDetail(sid) {
  var box = document.getElementById('detail-' + sid);
  if (!box) return;
  if (!box.innerHTML) box.innerHTML = '<div class=\"loading\">加载该用户可见的数据...</div>';
  fetchAPI('/api/live/user?session_id=' + encodeURIComponent(sid)).then(function(data) {
    if (data.status !== 'success') { box.innerHTML = '<div class=\"suggestion\">该用户会话不可用。</div>'; return; }
    var html = '';
    if (data.user) {
      html += '<h4>该用户身份（用它自己的令牌调 /api/v4/user 得到）</h4>' +
        '<table><tr><th>ID</th><th>用户名</th><th>名称</th><th>邮箱</th></tr>' +
        '<tr><td>' + escapeHtml(data.user.id || '') + '</td><td>' + escapeHtml(data.user.username || '') +
        '</td><td>' + escapeHtml(data.user.name || '') + '</td><td>' +
        escapeHtml(data.user.email || data.user.public_email || '') + '</td></tr></table>';
    }
    if (data.projects && data.projects.length) {
      html += '<h4>该用户有权限的项目（' + (data.project_count || data.projects.length) + '）</h4>' +
        '<table><tr><th>ID</th><th>项目路径</th></tr>';
      data.projects.slice(0, 20).forEach(function(p) {
        html += '<tr><td>' + p.id + '</td><td>' + escapeHtml(p.path_with_namespace || p.name) + '</td></tr>';
      });
      html += '</table><p class=\"suggestion\">换一个用户看，这份项目列表通常就不一样——每个令牌只能看到各自有权限的数据。</p>';
    }
    if (data.commits && data.commits.length) {
      html += '<h4>最近 Commits</h4><table><tr><th>SHA</th><th>标题</th><th>作者</th></tr>';
      data.commits.forEach(function(c) {
        html += '<tr><td><code>' + escapeHtml(c.short_id || c.id || '') + '</code></td><td>' +
          escapeHtml(c.title || '') + '</td><td>' + escapeHtml(c.author_name || '') + '</td></tr>';
      });
      html += '</table>';
    }
    // 写操作演示（都用这个用户的令牌）
    var pid = (data.projects && data.projects.length) ? data.projects[0].id : '';
    html += '<div class=\"demo-actions\">';
    if (data.write_demo_available && pid) {
      html += '<button class=\"btn btn-warning btn-sm js-star\" data-sid=\"' + sid + '\" data-pid=\"' + pid + '\">星标→取消星标</button>';
    }
    if (data.branch_demo_available && pid) {
      html += '<button class=\"btn btn-warning btn-sm js-branch\" data-sid=\"' + sid + '\" data-pid=\"' + pid + '\">建临时分支→删除</button>';
    }
    if (data.full_demo_available) {
      html += '<button class=\"btn btn-warning btn-sm js-full\" data-sid=\"' + sid + '\">综合 CRUD 演示</button>';
    }
    html += '</div><div class=\"demo-result\" id=\"demo-' + sid + '\"></div>';
    box.innerHTML = html;
    bindDetailDemoButtons(sid);
  }).catch(function(e) {
    box.innerHTML = '<div class=\"error-box\">加载失败：' + escapeHtml(e.error || String(e)) + '</div>';
  });
}

function bindDetailDemoButtons(sid) {
  var star = document.querySelector('.js-star[data-sid=\"' + sid + '\"]');
  if (star) star.onclick = function() { runStarDemo(sid, star.dataset.pid); };
  var branch = document.querySelector('.js-branch[data-sid=\"' + sid + '\"]');
  if (branch) branch.onclick = function() { runBranchDemo(sid, branch.dataset.pid); };
  var full = document.querySelector('.js-full[data-sid=\"' + sid + '\"]');
  if (full) full.onclick = function() { runFullDemo(sid); };
}

function runStarDemo(sid, pid) {
  var box = document.getElementById('demo-' + sid);
  if (box) box.innerHTML = '<div class=\"suggestion\">执行中...</div>';
  fetchAPI('/api/live/star-demo', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sid, project_id: pid })
  }).then(function(data) {
    if (box) box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '写操作演示完成') + '</div>';
  }).catch(function(e) {
    if (box) box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  });
}

function runBranchDemo(sid, pid) {
  var box = document.getElementById('demo-' + sid);
  if (box) box.innerHTML = '<div class=\"suggestion\">执行中...</div>';
  fetchAPI('/api/live/branch-demo', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sid, project_id: pid })
  }).then(function(data) {
    if (box) box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '分支操作演示完成') + '</div>';
  }).catch(function(e) {
    if (box) box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  });
}

function renderOperationTable(title, items) {
  var html = '<h4 style="margin:1rem 0 0.5rem">' + escapeHtml(title) + '</h4>';
  if (!items || !items.length) {
    return html + '<div class="suggestion">无记录</div>';
  }
  html += '<table><tr><th>步骤</th><th>状态</th><th>详情</th></tr>';
  items.forEach(function(item) {
    var status = item.status === 'ok' ? '成功' : '失败';
    html += '<tr><td>' + escapeHtml(item.step || '') + '</td><td>' + status + '</td><td>' +
      escapeHtml(item.detail || '') + '</td></tr>';
  });
  html += '</table>';
  return html;
}

function renderResourceSummary(resources) {
  if (!resources || (!resources.group && !resources.project)) return '';
  var html = '<h4 style="margin:1rem 0 0.5rem">当前临时资源</h4>';
  html += '<table><tr><th>类型</th><th>ID</th><th>名称</th></tr>';
  if (resources.group) {
    html += '<tr><td>群组</td><td>' + escapeHtml(resources.group.id || '') + '</td><td>' +
      escapeHtml(resources.group.name || '') + '</td></tr>';
  }
  if (resources.project) {
    html += '<tr><td>项目</td><td>' + escapeHtml(resources.project.id || '') + '</td><td>' +
      escapeHtml(resources.project.name || '') + '</td></tr>';
  }
  html += '</table>';
  return html;
}

function renderFullDemoResult(sid, data) {
  var html = '<div class="sim-summary">' + escapeHtml(data.summary || '综合演示已执行') + '</div>';
  html += renderOperationTable('创建步骤', data.operations || []);
  html += renderOperationTable('删除步骤', data.cleanup || []);
  html += renderResourceSummary(data.resources || {});
  if (data.cleanup_available) {
    html += '<div style="margin-top:0.75rem"><button class="btn btn-warning btn-sm js-full-cleanup" data-sid="' + sid + '">立即删除临时资源</button></div>';
  }
  if (data.suggestion) {
    html += '<div class="suggestion">' + escapeHtml(data.suggestion) + '</div>';
  }
  return html;
}

function bindFullDemoCleanup(sid) {
  var cleanupBtn = document.querySelector('.js-full-cleanup[data-sid=\"' + sid + '\"]');
  if (cleanupBtn) cleanupBtn.onclick = function() { runFullDemoCleanup(sid); };
}

function runFullDemo(sid) {
  var box = document.getElementById('demo-' + sid);
  if (!box) return;
  box.innerHTML = '<div class="suggestion">正在用该用户的令牌创建临时群组、项目、分支、文件、Issue、Tag、MR...</div>';
  fetchAPI('/api/live/full-demo', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sid })
  }).then(function(data) {
    box.innerHTML = renderFullDemoResult(sid, data);
    bindFullDemoCleanup(sid);
  }).catch(function(e) {
    if (e && (e.operations || e.cleanup)) {
      box.innerHTML = renderFullDemoResult(sid, e);
      bindFullDemoCleanup(sid);
    } else {
      box.innerHTML = '<div class="error-box">' + escapeHtml(e.error || String(e)) +
        (e.suggestion ? '<div class="suggestion">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    }
  });
}

function runFullDemoCleanup(sid) {
  var box = document.getElementById('demo-' + sid);
  if (!box) return;
  box.innerHTML = '<div class="suggestion">删除中...</div>';
  fetchAPI('/api/live/full-demo-cleanup', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sid })
  }).then(function(data) {
    box.innerHTML = renderFullDemoResult(sid, data);
    bindFullDemoCleanup(sid);
  }).catch(function(e) {
    if (e && (e.operations || e.cleanup)) {
      box.innerHTML = renderFullDemoResult(sid, e);
      bindFullDemoCleanup(sid);
    } else {
      box.innerHTML = '<div class="error-box">' + escapeHtml(e.error || String(e)) +
        (e.suggestion ? '<div class="suggestion">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    }
  });
}

// --- 统一的令牌过期倒计时：同时更新页面上所有用户卡片 ---
function startLiveCountdown() {
  if (liveCountdownTimer) clearInterval(liveCountdownTimer);
  function tick() {
    if (getRoute() !== 'live') { clearInterval(liveCountdownTimer); liveCountdownTimer = null; return; }
    document.querySelectorAll('.js-countdown').forEach(function(el) {
      var obtained = parseFloat(el.dataset.obtained);
      var expires = parseFloat(el.dataset.expires);
      if (!obtained || !expires) { el.textContent = '—'; return; }
      var left = Math.floor(obtained + expires - (Date.now() / 1000));
      if (left <= 0) {
        el.textContent = '已过期（可点「换新令牌」续期）';
        el.classList.add('token-expired');
      } else {
        var m = Math.floor(left / 60), s = left % 60;
        el.textContent = m + ' 分 ' + s + ' 秒后过期';
        el.classList.remove('token-expired');
      }
    });
  }
  tick();
  liveCountdownTimer = setInterval(tick, 1000);
}

function renderTokenVsOauthCompare() {
  return '<div class=\"compare-wrap\">' +
    '<h4 class=\"token-panel-title\">🆚 直接配 Token vs OAuth2 授权（尤其在「很多用户」时）</h4>' +
    '<table class=\"compare-table\">' +
    '<tr><th>对比项</th><th>直接配 Token（PAT）</th><th>OAuth2 授权码</th></tr>' +
    '<tr><td>100 个用户怎么接入</td><td>每人手动生成 PAT 再复制发给平台，混乱易错</td><td>每人点一下「同意授权」即可</td></tr>' +
    '<tr><td>应用要建几个</td><td>不涉及应用，就是一堆散落的密钥</td><td>只注册 1 个应用，全体用户共用它的身份</td></tr>' +
    '<tr><td>令牌归属</td><td>分不清哪串是谁的</td><td>每个用户一张独立令牌，清清楚楚</td></tr>' +
    '<tr><td>是否会过期</td><td>通常长期有效</td><td>短时效，到点自动失效</td></tr>' +
    '<tr><td>过期后怎么办</td><td>人工再去后台重新生成</td><td>后台用 refresh_token 自动续期，用户无感</td></tr>' +
    '<tr><td>撤销某一个人</td><td>要找到他那串 PAT 手动删</td><td>调 /oauth/revoke 单独吊销，不影响别人</td></tr>' +
    '<tr><td>用户碰不碰到令牌</td><td>要亲手复制密钥</td><td>全程不接触，令牌只在后台流转</td></tr>' +
    '</table></div>';
}

// --- 工具函数 ---
function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// --- 路由调度 ---
function render() {
  updateNav();
  var route = getRoute();
  switch(route) {
    case 'learn': renderLearn(); break;
    case 'flow': renderFlow(); break;
    case 'simulate': renderSimulate(); break;
    case 'live': renderLive(); break;
    default: renderHome();
  }
}

window.addEventListener('hashchange', render);
bindStopServer();
render();
})();
"""
