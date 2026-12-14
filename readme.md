# V2DL · Personal Digital Space

[Tiger 的个人数字空间](https://v2dl.net/)，记录思考、分享发现、尝试想法与展示作品。

Explore. Discover. Create. Experience.

## 本地预览

在仓库根目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，访问 [英文首页](http://127.0.0.1:8000/) 和 [中文首页](http://127.0.0.1:8000/zh/)。页面使用根路径资源，需通过 HTTP 预览。无需安装前端依赖或构建。

## 更新内容

- 分别编辑 `index.html` 和 `zh/index.html`。更新作品时核对两页的名称、描述、链接和顺序。
- 个人短片入口为 [英文版](https://v2dl.net/#film) 和 [中文版](https://v2dl.net/zh/#film)。两页共用 `assets/media/hacking4fun/` 下的 MP4（H.264/AAC，Fast Start）和 WebP 封面。替换成片时同步核对两页文字稿、时长和封面，仅提交网页播放版与封面，母版和制作素材不提交。
- 视觉变量和布局在 `assets/css/main.css`。主题偏好由 `assets/js/main.js` 在加载样式前读取，避免刷新时短暂显示错误主题。
- 新增公开路径时同步核对 canonical、语言链接、sitemap 与发布清单。公众号通过微信搜索 Hacking4fun 访问。

## 发布

自定义域名由 `CNAME` 指向 v2dl.net。经审查合入 master 后，GitHub Actions 按 [.github/workflows/static.yml](.github/workflows/static.yml) 的清单打包到 _site 并发布至 GitHub Pages。手动运行也仅允许 master。保留既有 PDF、ads.txt 与腾讯验证路径。仓库文档不会打包进站点，公开仓库内仍禁止放入秘密。

参阅 [设计规范](DESIGN.md)、[建设路线](ROADMAP.md) 与 [开发指南](AGENTS.md)。
