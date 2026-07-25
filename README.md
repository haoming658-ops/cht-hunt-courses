# CHT 網路獵捕組／追蹤隊 · 訓練教材（靜態站）

藍隊／CTI／SOC／獵捕等課程 HTML，透過 **GitHub Pages** 部署，手機可用瀏覽器直接開啟。

## 線上閱讀

- **Pages 網址**：https://haoming658-ops.github.io/cht-hunt-courses/
- 倉庫：https://github.com/haoming658-ops/cht-hunt-courses
- 本機預覽：開啟 `courses/index.html`

## 部署方式

本倉庫以 GitHub Actions（`.github/workflows/deploy-pages.yml`）將 `courses/` 目錄發佈為 GitHub Pages 站點根目錄。

推送到 `main` 後自動部署；亦可在 Actions 手動觸發 **Deploy Pages**。

## 維護

- 樣式來源：`courses/styles.css`
- 若改 CSS，執行：`python courses/_inline_css.py`，再 commit / push

---

# CHT 网络猎捕组／追踪队 · 训练教材（静态站）

## 在线阅读

- **Pages 网址**：https://haoming658-ops.github.io/cht-hunt-courses/
- 仓库：https://github.com/haoming658-ops/cht-hunt-courses
- 本地预览：打开 `courses/index.html`

推送到 `main` 后自动部署。改 CSS 后请执行 `python courses/_inline_css.py` 再 push。
