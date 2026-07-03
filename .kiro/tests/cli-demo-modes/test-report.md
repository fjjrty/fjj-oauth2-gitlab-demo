# 测试报告 — cli-demo-modes

## 测试概要

| 项目 | 值 |
|------|-----|
| Feature | cli-demo-modes |
| 测试时间 | 2026-07-03 05:48 UTC |
| 测试地址 | http://localhost:5173 |
| 测试方法 | chrome-devtools MCP（端到端 UI 测试）|
| 项目大类 | web-frontend |
| 用例总数 | 6 |
| 通过 | 6 |
| 失败 | 0 |
| 结果 | ✅ PASS |

## 执行结果

| 用例 | 名称 | 关联需求 | 结果 | 备注 |
|------|------|----------|------|------|
| TC-001 | 首页三模式导航入口展示 | FR-002 (AC2.1) | ✅ PASS | 标题、导航栏、三模式卡片均正常 |
| TC-002 | Learn 模式内容展示与折叠 | FR-003 (AC3.1, AC3.2) | ✅ PASS | 5 个知识点折叠面板正常 |
| TC-003 | Simulate 模式分步执行 | FR-004 (AC4.1, AC4.2) | ✅ PASS | 分步按钮可用，步骤内容含 HTTP 请求/响应/解说 |
| TC-004 | Simulate 模式一口气跑完 | FR-004 (AC4.3, AC4.4) | ✅ PASS | 7 步自动播放 + 完成摘要（含安全细节） |
| TC-005 | Live 模式凭证表单展示 | FR-005 (AC5.1) | ✅ PASS | 5 个字段表单完整，未配置时有警告 |
| TC-006 | 模式切换无刷新 | FR-002 (AC2.2, AC2.3) | ✅ PASS | SPA Hash 路由，window 标记变量全程存活 |

## 详细验证

### TC-001: 首页三模式导航入口展示

- **截图**: TC-001-1-homepage.png
- **验证点**:
  - 页面标题「GitLab × OAuth2 教学控制台」✅
  - 导航栏包含「首页」「Learn」「Simulate」「Live」四个链接 ✅
  - 内容区展示三模式卡片，按推荐学习顺序标注（① ② ③） ✅
  - 各卡片包含模式名称和简要描述 ✅

### TC-002: Learn 模式内容展示与折叠

- **截图**: TC-002-1-learn-mode.png
- **验证点**:
  - 点击 Learn 链接后 URL 变为 #/learn ✅
  - 展示 5 大知识点分节（DisclosureTriangle 折叠面板）：
    1. OAuth2 到底解决什么问题？ ✅
    2. OAuth2 的四个角色 ✅
    3. 授权码流程 ✅
    4. GitLab 侧需要提供/配置什么？ ✅
    5. access_token、refresh_token、state 各是什么 ✅
  - 折叠/展开交互：点击展开显示详细内容，再次点击收起 ✅

### TC-003: Simulate 模式分步执行

- **截图**: TC-003-1-simulate-step.png
- **验证点**:
  - 起始状态展示标题「OAuth2 授权码流程 · 模拟」✅
  - 提供「开始分步」和「一口气跑完」两个按钮 ✅
  - 点击「开始分步」后：
    - 按钮变为「下一步」 ✅
    - 展示步骤 1：第三方平台拼授权 URL，含 GET 请求详情 ✅
    - 展示 HTTP 请求内容 + 解说文字 ✅
  - 点击「下一步」展示步骤 2：用户登录并同意授权 ✅

### TC-004: Simulate 模式一口气跑完

- **截图**: TC-004-1-simulate-all-top.png, TC-004-2-simulate-all-summary.png
- **验证点**:
  - 点击「一口气跑完」后自动依次展示所有步骤 ✅
  - 共 7 个步骤完整展示：
    1. Client 拼授权 URL ✅
    2. 用户登录同意 ✅
    3. GitLab 签发 code ✅
    4. Client 校验 state ✅
    5. Client 用 code+secret 换 token ✅
    6. Client 带 token 调 API ✅
    7. 反面演示：伪造 token 被拒 ✅
  - 流程摘要包含：
    - state 校验通过 ✅
    - code 一次性验证 ✅
    - 无效 token 被拒 (401) ✅
    - 完整链路走通 ✅
    - 核心安全机制总结 ✅

### TC-005: Live 模式凭证表单展示

- **截图**: TC-005-1-live-form.png
- **验证点**:
  - URL 变为 #/live ✅
  - 显示警告「⚠️ 尚未配置凭证」 ✅
  - 表单字段完整：
    - GitLab 地址（有默认值） ✅
    - Client ID (Application ID) ✅
    - Client Secret ✅
    - Redirect URI（默认 http://localhost:8765/callback） ✅
    - Scope（默认 read_api） ✅
  - 输入框可点击聚焦 ✅
  - 「保存配置并继续」按钮存在 ✅

### TC-006: 模式切换无刷新

- **截图**: TC-006-1-no-refresh.png
- **验证方法**: 在 window 上设置 `__test_no_refresh_marker = 'alive'`，切换所有模式后检查标记是否仍存在
- **验证点**:
  - Live → Learn：marker='alive', hash='#/learn' ✅
  - Learn → Simulate：marker='alive', hash='#/simulate' ✅
  - Simulate → Live：marker='alive', hash='#/live' ✅
  - Live → 首页：marker='alive', hash='#/home' ✅
  - 结论：所有模式切换均为 SPA Hash 路由，无整页刷新 ✅

## 需求覆盖率

| 需求 | 验收标准 | 覆盖用例 | 结果 |
|------|----------|----------|------|
| FR-002 | AC2.1 三模式导航入口 | TC-001 | ✅ |
| FR-002 | AC2.2 点击切换无刷新 | TC-006 | ✅ |
| FR-002 | AC2.3 返回/切换导航 | TC-006 | ✅ |
| FR-003 | AC3.1 五大知识点展示 | TC-002 | ✅ |
| FR-003 | AC3.2 折叠展开交互 | TC-002 | ✅ |
| FR-004 | AC4.1 分步操作 | TC-003 | ✅ |
| FR-004 | AC4.2 HTTP 请求/响应/解说 | TC-003 | ✅ |
| FR-004 | AC4.3 一口气跑完 | TC-004 | ✅ |
| FR-004 | AC4.4 完成摘要 | TC-004 | ✅ |
| FR-005 | AC5.1 凭证配置表单 | TC-005 | ✅ |

## 未覆盖项（无法在当前环境测试）

| 需求 | 验收标准 | 原因 |
|------|----------|------|
| FR-001 | AC1.1 无参命令启动 | CLI 行为，非 UI 测试范围（已通过启动验证确认可用） |
| FR-001 | AC1.2 自动打开浏览器 | 需要桌面环境 |
| FR-001 | AC1.3 --port 参数 | CLI 行为 |
| FR-001 | AC1.4 端口占用报错 | CLI 行为 |
| FR-005 | AC5.2 开始授权按钮 | 需要有效 GitLab OAuth 凭证 |
| FR-005 | AC5.3 token 展示 | 需要完成真实授权流程 |
| FR-005 | AC5.4 错误处理 | 需要特定错误触发条件 |
| FR-006 | AC6.1 无 pip 依赖 | 已通过启动验证确认（纯标准库运行） |
| FR-006 | AC6.2 内嵌静态资源 | 已通过页面加载确认（无外部 CDN 请求） |

## 截图清单

| 文件 | 描述 |
|------|------|
| TC-001-1-homepage.png | 首页三模式卡片展示 |
| TC-002-1-learn-mode.png | Learn 模式折叠面板 |
| TC-003-1-simulate-step.png | Simulate 分步执行（步骤 1-2） |
| TC-004-1-simulate-all-top.png | Simulate 一口气跑完（顶部） |
| TC-004-2-simulate-all-summary.png | Simulate 完成摘要 |
| TC-005-1-live-form.png | Live 模式凭证表单 |
| TC-006-1-no-refresh.png | 模式切换回首页状态 |

<!-- TEST_RESULT: PASS -->

<!-- TEST_SUMMARY
{
  "total": 6,
  "passed": 6,
  "failed": 0,
  "result": "PASS",
  "project_category": "web-frontend",
  "test_method": "chrome-devtools",
  "failed_cases": [],
  "failed_requests": []
}
-->
