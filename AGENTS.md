# V2DL 开发指南

- 使用中文沟通和记录，单次聚焦一项任务。先阅读 README、DESIGN.md、ROADMAP.md 和相关源码，核对工作区与部署清单。复杂任务分步记录进度。
- 终端使用 bash -lc 并指定工作目录，优先 rg，涉及当前时间用 date 核对。先建立测试基线，再做最小修改。
- 使用原生 HTML、CSS、Vanilla JS。保持静态、无构建、无框架、无第三方运行时请求。禁止提前创建后续阶段占位页面。
- 首页在 index.html 和 zh/index.html，保持锚点一致。样式集中在 assets/css/main.css，主题增强在 assets/js/main.js。无 JS 时正文、导航、语言链接、折叠区和系统配色均应可用。
- 保留用户文案、域名与已有公开路径。新增公开文件核对 .github/workflows/static.yml。禁止上传整个仓库、引入追踪、修改敏感文件、生成目录或覆盖用户改动。
- 修改超过三个文件、删除文件或大段代码、引入依赖、改变公共接口及高风险操作须提前确认。独立分支开发，提交按 type(scope): subject 单一目的组织。未经授权不推送、合并或部署。

## 验收

1. 按工作流清单打包，用 python3 -m http.server 8000 --bind 127.0.0.1 --directory _site 预览。检查 /、/zh/、404.html、旧路径、作品和联系入口。
2. 核对标题、描述、canonical、hreflang、OG、JSON-LD、robots、sitemap 和图标。
3. 测试系统、深色和浅色，跨语言持久化、禁用存储、无 JS、Tab、Enter、跳过导航、焦点与对比度。
4. 检查 320、375、390、768、1024、1440px 及宽屏、200% 缩放，保存代表性截图。
5. 单页 HTML+CSS+JS 未压缩目标 ≤50 KB。Lighthouse 性能、无障碍、SEO 各 ≥95，LCP ≤2.5s、CLS ≤0.1，真实用户 INP p75 ≤200ms。注明实验条件、未测项和遗留问题。
