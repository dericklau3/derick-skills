# Chrome 与 Google 搜索图标

浏览器标签、移动端主屏和 Google 搜索结果分别测试。先检查最终首页 head、框架自动生成的 metadata、实际图标 URL 和响应头。浏览器能显示 SVG 不能证明 Google 已采用它。根目录缺少 ICO 也不能单独证明故障原因。

## 生成与接入

只读取用户允许的品牌源文件。权限不明确时从现有声明和项目约定确定候选，无法确定品牌时再询问。不要批量读取图片目录。只诊断时不重新导出。已有合适图标则复用。

需要转换时可在技能目录运行 [生成脚本](../scripts/generate_favicons.py)，把参数换成实际绝对路径。输出目录必须尚不存在，依赖由 uv 在项目外管理。

```sh
uv run scripts/generate_favicons.py /path/to/logo.svg /path/to/new-icons
```

脚本接受可信、独立的矢量 SVG 或长边至少 192 像素的 PNG，等比居中、透明补边。先确认 SVG 不含外链，字体应转路径。检查窄长图形、过多留白、浅色背景及透明边缘在小尺寸下是否可辨。必要时由用户指定简化图形或触屏图标底色。无 uv 时可用项目现有渲染器实现同等输出和检查。

将确认的产物放入实际发布目录。以下为根域部署的兼容组合，按项目 base path、框架和已有约定调整。图标文件名保持稳定，保留需要的 SVG 或 manifest 入口，避免重复或冲突。使用共享 head 覆盖首页、嵌套页面和错误页。

```html
<link rel="icon" type="image/x-icon" sizes="16x16 32x32 48x48" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
```

## 验收

- 以当前 [Google 官方说明](https://developers.google.com/search/docs/appearance/favicon-in-search) 为准。Google 按主机名选图标，优先提供稳定可访问的正方形 PNG，推荐大于 48×48。子路径应用还需检查主机首页。确认 Googlebot 可抓取首页、Googlebot-Image 可抓取图标。
- 验证生产产物 head 的 href 从真实页面解析后正确，每个资源无需登录、直接返回 200、MIME 与实际编码一致。检查 PNG 边长与 ICO 各帧，防止静态回退返回 HTML。服务端白名单包含 ICO 和 PNG，打包及解码走二进制路径。允许读取时比对原始导出、构建产物和响应字节。
- 检查浏览器缓存、服务工作线程、CDN 和旧 404 缓存。使用干净浏览器验证标签页，必要时在授权范围内刷新缓存。若用户仅允许响应头检查，报告未验证的尺寸、内容和展示效果。
- 搜索结果仍显示默认图标时，对照 Google 最后抓取时间和发布时间。授权后可请求重抓首页，避免反复改 URL 或重复提交。区分已部署、已抓取与搜索结果已展示。
