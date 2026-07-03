"""
gitlab_oauth2_demo
==================

一个用于「教学」的 Python 程序，帮助你理解 GitLab 与 OAuth2 之间的协作关系。

它包含三种模式：

1. learn     —— 纯文字讲解 OAuth2 的核心概念，以及 GitLab 在其中扮演的角色（离线，不联网）。
2. simulate  —— 在本机进程内「模拟」一整套 OAuth2 授权码流程，逐步打印每个请求/响应并配上解说，
                无需真实凭证、无需浏览器、不联网。适合先建立直觉。
3. live      —— 对接你公司真实的 GitLab，走一遍完整的授权码流程，并调用 API 拉取你有权限的项目和 commit。

推荐学习顺序：learn -> simulate -> live
"""

__version__ = "1.0.0"
