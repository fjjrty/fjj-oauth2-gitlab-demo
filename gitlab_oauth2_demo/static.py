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
var livePolling = null;

function renderLive() {
  if (livePolling) { clearInterval(livePolling); livePolling = null; }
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

function renderLiveReady(statusData) {
  app.innerHTML =
    '<h2 style=\"margin-bottom:1rem\">Live — 连接真实 GitLab</h2>' +
    '<div class=\"live-status configured\">' +
      '<strong>✅ 凭证已配置</strong><pre style=\"margin-top:0.5rem;font-size:0.8rem\">' +
      escapeHtml(statusData.config_summary || '') + '</pre></div>' +
    '<div style=\"margin-top:1rem\">' +
      '<button class=\"btn btn-warning\" id=\"btn-authorize\">开始 OAuth2 授权</button>' +
      ' <button class=\"btn btn-secondary\" id=\"btn-reconfig\">重新配置</button>' +
    '</div>' +
    '<div id=\"live-result\"></div>';

  document.getElementById('btn-authorize').onclick = doAuthorize;
  document.getElementById('btn-reconfig').onclick = function() {
    fetchAPI('/api/live/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reset: true })
    }).then(function() { renderLive(); });
  };
}

function doAuthorize() {
  var btn = document.getElementById('btn-authorize');
  btn.disabled = true; btn.textContent = '请求中...';
  fetchAPI('/api/live/authorize', { method: 'POST' }).then(function(data) {
    if (data.authorize_url) {
      window.open(data.authorize_url, '_blank');
      btn.textContent = '等待授权回调...';
      document.getElementById('live-result').innerHTML =
        '<p style=\"margin-top:1rem;color:#666\">已在新窗口打开 GitLab 授权页，请登录并同意授权。完成后此处将自动刷新结果。</p>';
      startPolling();
    }
  }).catch(function(e) {
    btn.disabled = false; btn.textContent = '开始 OAuth2 授权';
    document.getElementById('live-result').innerHTML =
      '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  });
}

function startPolling() {
  if (livePolling) clearInterval(livePolling);
  livePolling = setInterval(function() {
    fetchAPI('/api/live/result').then(function(data) {
      if (data.status === 'waiting') return;
      clearInterval(livePolling); livePolling = null;
      if (data.status === 'success') {
        renderLiveSuccess(data);
      } else {
        document.getElementById('live-result').innerHTML =
          '<div class=\"error-box\">' + escapeHtml(data.error || '授权失败') +
          (data.suggestion ? '<div class=\"suggestion\">' + escapeHtml(data.suggestion) + '</div>' : '') + '</div>';
      }
    });
  }, 2000);
}

function renderLiveSuccess(data) {
  var html = '<div class=\"live-result\"><h3>✅ 授权成功</h3>' +
    '<p><strong>Access Token (脱敏):</strong> <code>' + escapeHtml(data.token_masked || '') + '</code></p>';
  html += renderTokenLifecycle(data);
  html += renderTokenVsOauthCompare();
  if (data.user) {
    html += '<h4 style=\"margin:1rem 0 0.5rem\">当前用户</h4>' +
      '<table><tr><th>ID</th><th>用户名</th><th>名称</th><th>邮箱</th></tr>' +
      '<tr><td>' + escapeHtml(data.user.id || '') + '</td><td>' + escapeHtml(data.user.username || '') +
      '</td><td>' + escapeHtml(data.user.name || '') + '</td><td>' +
      escapeHtml(data.user.email || data.user.public_email || '') + '</td></tr></table>';
  }
  if (data.projects && data.projects.length) {
    var projectCount = data.project_count || data.projects.length;
    html += '<h4 style=\"margin:1rem 0 0.5rem\">全部项目（' + projectCount + '）</h4>' +
      '<table><tr><th>ID</th><th>项目路径</th></tr>';
    data.projects.forEach(function(p) {
      html += '<tr><td>' + p.id + '</td><td>' + escapeHtml(p.path_with_namespace || p.name) + '</td></tr>';
    });
    html += '</table>';
  }
  if (data.branches && data.branches.length) {
    html += '<h4 style=\"margin:1rem 0 0.5rem\">分支列表样例</h4>' +
      '<table><tr><th>分支</th><th>默认</th><th>保护</th></tr>';
    data.branches.forEach(function(branch) {
      html += '<tr><td>' + escapeHtml(branch.name || '') + '</td><td>' +
        (branch.default ? '是' : '否') + '</td><td>' + (branch.protected ? '是' : '否') + '</td></tr>';
    });
    html += '</table>';
  }
  if (data.repository_tree && data.repository_tree.length) {
    html += '<h4 style=\"margin:1rem 0 0.5rem\">仓库目录样例</h4>' +
      '<table><tr><th>类型</th><th>路径</th></tr>';
    data.repository_tree.forEach(function(item) {
      html += '<tr><td>' + escapeHtml(item.type || '') + '</td><td>' + escapeHtml(item.path || item.name || '') + '</td></tr>';
    });
    html += '</table>';
  }
  if (data.commits && data.commits.length) {
    html += '<h4 style=\"margin:1rem 0 0.5rem\">最近 Commits</h4><table><tr><th>SHA</th><th>标题</th><th>作者</th></tr>';
    data.commits.forEach(function(c) {
      html += '<tr><td><code>' + escapeHtml(c.short_id || c.id || '') + '</code></td>' +
        '<td>' + escapeHtml(c.title || '') + '</td><td>' + escapeHtml(c.author_name || '') + '</td></tr>';
    });
    html += '</table>';
  }
  if (data.write_demo_available && data.projects && data.projects.length) {
    html += '<div style=\"margin-top:1rem\">' +
      '<button class=\"btn btn-warning\" id=\"btn-star-demo\" data-project-id=\"' + data.projects[0].id + '\">执行写操作演示</button>' +
      '<div id=\"write-demo-result\" style=\"margin-top:0.75rem\"></div></div>';
  }
  if (data.branch_demo_available && data.projects && data.projects.length) {
    html += '<div style=\"margin-top:0.75rem\">' +
      '<button class=\"btn btn-warning\" id=\"btn-branch-demo\" data-project-id=\"' + data.projects[0].id + '\">创建临时分支并删除</button>' +
      '<div id=\"branch-demo-result\" style=\"margin-top:0.75rem\"></div></div>';
  }
  if (data.full_demo_available) {
    html += '<div style=\"margin-top:0.75rem\">' +
      '<button class=\"btn btn-warning\" id=\"btn-full-demo\">创建临时资源</button>' +
      '<div id=\"full-demo-result\" style=\"margin-top:0.75rem\"></div></div>';
  }
  html += '</div>';
  document.getElementById('live-result').innerHTML = html;
  bindTokenLifecycleButtons();
  var starDemoBtn = document.getElementById('btn-star-demo');
  if (starDemoBtn) { starDemoBtn.onclick = runStarDemo; }
  var branchDemoBtn = document.getElementById('btn-branch-demo');
  if (branchDemoBtn) { branchDemoBtn.onclick = runBranchDemo; }
  var fullDemoBtn = document.getElementById('btn-full-demo');
  if (fullDemoBtn) { fullDemoBtn.onclick = runFullDemo; }
  var btn = document.getElementById('btn-authorize');
  if (btn) { btn.disabled = false; btn.textContent = '重新授权'; }
  startTokenCountdown();
}

// --- 令牌生命周期面板：展示 OAuth2 令牌区别于静态 token 的关键特征 ---
var tokenCountdownTimer = null;

function renderTokenLifecycle(data) {
  var html = '<div class=\"token-panel\">' +
    '<h4 class=\"token-panel-title\">🔑 令牌生命周期（这是 OAuth2 和「直接配 Token」最大的不同）</h4>' +
    '<div class=\"token-grid\">';
  html += tokenField('access_token（脱敏）', data.token_masked || '—');
  html += tokenField('refresh_token（脱敏）', data.refresh_token_masked || '（本次未返回）');
  html += tokenField('token_type', data.token_type || '—');
  html += tokenField('scope（授权范围）', data.scope || '—');
  var expiresText = data.expires_in ? (data.expires_in + ' 秒') : '—';
  html += tokenField('expires_in（有效期）', expiresText);
  html += '<div class=\"token-field\"><span class=\"token-label\">距离过期</span>' +
    '<span class=\"token-value\" id=\"token-countdown\" data-obtained=\"' + (data.obtained_at || '') +
    '\" data-expires=\"' + (data.expires_in || '') + '\">计算中...</span></div>';
  html += tokenField('已静默刷新次数', String(data.refresh_count || 0));
  html += '</div>';

  // 操作按钮：刷新 / 撤销
  html += '<div class=\"token-actions\">';
  if (data.can_refresh) {
    html += '<button class=\"btn btn-primary\" id=\"btn-refresh-token\">🔄 用 refresh_token 换新令牌</button>';
  }
  if (data.can_revoke) {
    html += '<button class=\"btn btn-danger\" id=\"btn-revoke-token\">🚫 撤销当前令牌</button>';
  }
  if (data.revoked) {
    html += '<span class=\"token-revoked-tag\">当前令牌已被撤销</span>';
  }
  html += '</div>';
  html += '<div id=\"token-op-result\"></div>';
  html += '<p class=\"token-hint\">试试点「换新令牌」：你会看到 access_token 变了，但<strong>没有让你重新登录</strong>——' +
    '这是 refresh_token 在后台悄悄续期。再点「撤销当前令牌」，程序会立刻用这张 token 调一次 API，让你看到它变成 401 失效。' +
    '静态配置的 Token 这两件事都做不到。</p>';
  html += '</div>';
  return html;
}

function tokenField(label, value) {
  return '<div class=\"token-field\"><span class=\"token-label\">' + escapeHtml(label) +
    '</span><span class=\"token-value\">' + escapeHtml(value) + '</span></div>';
}

function renderTokenVsOauthCompare() {
  return '<div class=\"compare-wrap\">' +
    '<h4 class=\"token-panel-title\">🆚 直接配 Token vs OAuth2 授权</h4>' +
    '<table class=\"compare-table\">' +
    '<tr><th>对比项</th><th>直接配 Token（PAT）</th><th>OAuth2 授权码</th></tr>' +
    '<tr><td>怎么拿到</td><td>去 GitLab 后台手动生成，复制粘贴</td><td>用户在 GitLab 点「同意授权」自动下发</td></tr>' +
    '<tr><td>是否会过期</td><td>通常长期有效 / 手动设过期</td><td>短时效（如 2 小时），到点自动失效</td></tr>' +
    '<tr><td>过期后怎么办</td><td>人工再去后台重新生成</td><td>后台用 refresh_token 自动续期，用户无感</td></tr>' +
    '<tr><td>权限范围</td><td>创建时勾一次，较粗放</td><td>每次授权按 scope 精确控制</td></tr>' +
    '<tr><td>能否随时撤销</td><td>只能去后台手动删</td><td>调 /oauth/revoke 即时精确吊销</td></tr>' +
    '<tr><td>用户碰不碰到令牌</td><td>要亲手复制这串密钥</td><td>全程不接触，令牌只在后台流转</td></tr>' +
    '</table></div>';
}

function startTokenCountdown() {
  if (tokenCountdownTimer) { clearInterval(tokenCountdownTimer); tokenCountdownTimer = null; }
  function tick() {
    var el = document.getElementById('token-countdown');
    if (!el) { if (tokenCountdownTimer) { clearInterval(tokenCountdownTimer); tokenCountdownTimer = null; } return; }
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
  }
  tick();
  tokenCountdownTimer = setInterval(tick, 1000);
}

function bindTokenLifecycleButtons() {
  var refreshBtn = document.getElementById('btn-refresh-token');
  if (refreshBtn) { refreshBtn.onclick = runRefreshToken; }
  var revokeBtn = document.getElementById('btn-revoke-token');
  if (revokeBtn) { revokeBtn.onclick = runRevokeToken; }
}

function runRefreshToken() {
  var btn = document.getElementById('btn-refresh-token');
  var box = document.getElementById('token-op-result');
  if (!btn || !box) return;
  btn.disabled = true; btn.textContent = '刷新中...';
  fetchAPI('/api/live/refresh-token', { method: 'POST' }).then(function(data) {
    box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '刷新完成') + '</div>';
    // 刷新后重新拉取最新结果，更新面板里的 token 和倒计时
    fetchAPI('/api/live/result').then(function(r) {
      if (r.status === 'success') { renderLiveSuccess(r); }
    });
  }).catch(function(e) {
    box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    btn.disabled = false; btn.textContent = '🔄 用 refresh_token 换新令牌';
  });
}

function runRevokeToken() {
  var btn = document.getElementById('btn-revoke-token');
  var box = document.getElementById('token-op-result');
  if (!btn || !box) return;
  btn.disabled = true; btn.textContent = '撤销中...';
  fetchAPI('/api/live/revoke-token', { method: 'POST' }).then(function(data) {
    box.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '撤销完成') + '</div>';
    fetchAPI('/api/live/result').then(function(r) {
      if (r.status === 'success') { renderLiveSuccess(r); }
    });
  }).catch(function(e) {
    box.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    btn.disabled = false; btn.textContent = '🚫 撤销当前令牌';
  });
}

function runStarDemo() {
  var btn = document.getElementById('btn-star-demo');
  var resultBox = document.getElementById('write-demo-result');
  if (!btn || !resultBox) return;
  btn.disabled = true;
  btn.textContent = '执行中...';
  fetchAPI('/api/live/star-demo', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project_id: btn.dataset.projectId })
  }).then(function(data) {
    resultBox.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '写操作演示完成') + '</div>';
  }).catch(function(e) {
    resultBox.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  }).finally(function() {
    btn.disabled = false;
    btn.textContent = '再次执行写操作演示';
  });
}

function runBranchDemo() {
  var btn = document.getElementById('btn-branch-demo');
  var resultBox = document.getElementById('branch-demo-result');
  if (!btn || !resultBox) return;
  btn.disabled = true;
  btn.textContent = '执行中...';
  fetchAPI('/api/live/branch-demo', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project_id: btn.dataset.projectId })
  }).then(function(data) {
    resultBox.innerHTML = '<div class=\"sim-summary\">' + escapeHtml(data.message || '分支操作演示完成') + '</div>';
  }).catch(function(e) {
    resultBox.innerHTML = '<div class=\"error-box\">' + escapeHtml(e.error || String(e)) +
      (e.suggestion ? '<div class=\"suggestion\">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
  }).finally(function() {
    btn.disabled = false;
    btn.textContent = '再次创建临时分支并删除';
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

function renderFullDemoResult(data) {
  var html = '<div class="sim-summary">' + escapeHtml(data.summary || '综合演示已执行') + '</div>';
  html += renderOperationTable('创建步骤', data.operations || []);
  html += renderOperationTable('删除步骤', data.cleanup || []);
  html += renderResourceSummary(data.resources || {});
  if (data.cleanup_available) {
    html += '<div style="margin-top:0.75rem"><button class="btn btn-warning" id="btn-full-demo-cleanup">立即删除临时资源</button></div>';
  }
  if (data.suggestion) {
    html += '<div class="suggestion">' + escapeHtml(data.suggestion) + '</div>';
  }
  return html;
}

function bindFullDemoCleanup() {
  var cleanupBtn = document.getElementById('btn-full-demo-cleanup');
  if (cleanupBtn) { cleanupBtn.onclick = runFullDemoCleanup; }
}

function runFullDemo() {
  var btn = document.getElementById('btn-full-demo');
  var resultBox = document.getElementById('full-demo-result');
  if (!btn || !resultBox) return;
  btn.disabled = true;
  btn.textContent = '执行中...';
  resultBox.innerHTML = '<div class="suggestion">正在创建临时群组、项目、分支、文件、Issue、Tag、MR，创建后由你手动点击删除...</div>';
  fetchAPI('/api/live/full-demo', { method: 'POST' }).then(function(data) {
    resultBox.innerHTML = renderFullDemoResult(data);
    bindFullDemoCleanup();
  }).catch(function(e) {
    if (e && (e.operations || e.cleanup)) {
      resultBox.innerHTML = renderFullDemoResult(e);
      bindFullDemoCleanup();
    } else {
      resultBox.innerHTML = '<div class="error-box">' + escapeHtml(e.error || String(e)) +
        (e.suggestion ? '<div class="suggestion">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    }
  }).finally(function() {
    btn.disabled = false;
    btn.textContent = '创建临时资源';
  });
}

function runFullDemoCleanup() {
  var btn = document.getElementById('btn-full-demo-cleanup');
  var resultBox = document.getElementById('full-demo-result');
  if (!btn || !resultBox) return;
  btn.disabled = true;
  btn.textContent = '删除中...';
  fetchAPI('/api/live/full-demo-cleanup', { method: 'POST' }).then(function(data) {
    resultBox.innerHTML = renderFullDemoResult(data);
    bindFullDemoCleanup();
  }).catch(function(e) {
    if (e && (e.operations || e.cleanup)) {
      resultBox.innerHTML = renderFullDemoResult(e);
      bindFullDemoCleanup();
    } else {
      resultBox.innerHTML = '<div class="error-box">' + escapeHtml(e.error || String(e)) +
        (e.suggestion ? '<div class="suggestion">' + escapeHtml(e.suggestion) + '</div>' : '') + '</div>';
    }
  });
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
