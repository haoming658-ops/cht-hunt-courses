# CHT 網路獵捕組／追蹤隊 · 訓練教材（靜態站）

藍隊／CTI／SOC／獵捕等課程 HTML，透過 **GitHub Pages** 部署，手機可用瀏覽器直接開啟。

## 線上閱讀

- **Pages 網址**（部署完成後）：見下方簡体說明或 Actions 部署結果
- 本機預覽：開啟 `courses/index.html`

## 部署方式

本倉庫以 GitHub Actions（`.github/workflows/deploy-pages.yml`）將 `courses/` 目錄發佈為 GitHub Pages 站點根目錄。

推送到 `main` 後自動部署；亦可在 Actions 手動觸發 **Deploy Pages**。

## 維護

- 樣式來源：`courses/styles.css`
- 若改 CSS，執行：`python courses/_inline_css.py`，再 commit / push

---

# CHT 网络猎捕组／追踪队 · 训练教材（静态站）

蓝队／CTI／SOC／猎捕等课程 HTML，通过 **GitHub Pages** 部署，手机可用浏览器直接打开。

## 在线阅读

- **Pages 网址**：以 GitHub Actions 部署成功后显示为准（仓库 Settings → Pages）
- 本地预览：打开 `courses/index.html`

## 部署方式

本仓库用 GitHub Actions（`.github/workflows/deploy-pages.yml`）将 `courses/` 发布为站点根目录。推送到 `main` 后自动部署。

## 维护

- 样式来源：`courses/styles.css`
- 若改 CSS，执行：`python courses/_inline_css.py`，再 commit / push