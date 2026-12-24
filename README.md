# American Action Comic v2.0

美式電影化動態漫畫風格的 Agent Skill。用同一套視覺規則，製作網站、App、海報與插畫、動態分鏡、遊戲美術、簡報和資訊圖表。

![Ridge Relay 原創範例插畫](assets/examples/ridge-relay.png)

它轉化的是視覺原則，不會複製既有人物、品牌或原始鏡頭。

## 核心風格

所有作品都以這六項視覺特徵為基礎：

| 風格特徵 | 說明 |
|---|---|
| **Western Comic Inking**<br>美式漫畫墨線 | 墨線粗細有變化，清楚刻畫人物的面部結構與肌肉線條 |
| **Dimensional Cel Shading**<br>立體賽璐璐陰影 | 用塊面陰影表現立體感，而非單純平塗色彩 |
| **Extreme Foreshortening**<br>強烈透視 | 誇張的近大遠小、超低角度與強烈的空間透視 |
| **Cinematic Lighting**<br>電影感光線 | 以深色空間、暖色地面和聚光燈營造明暗層次 |
| **Graphic Motion FX**<br>圖像化動態特效 | 速度線、火焰、衝擊粒子與方向性動態效果 |
| **Stylized Realism**<br>風格化寫實 | 保留真實的人體比例與物理重量 |

## 三種風格變體

在核心風格之上，可以選擇三種變體，調整光線、構圖、配色和特效強度。

| 變體 | 視覺特徵 | 主要配色 | 適合用途 |
|---|---|---|---|
| **`arena-noir`**<br>暗場聚光 | 深炭灰背景、集中的頂部硬光、低角度鏡頭、適中的墨線 | 炭黑 `#171a1c`<br>琥珀金 `#f4b64b`<br>霧藍 `#8bb2c8` | 寫實敘事、沉浸式主視覺 |
| **`pulp-kinetic`**<br>高能衝擊 | 強對比色塊、更粗的墨線、銳角構圖、少量速度線或火焰 | 暖米黃 `#f4dfb4`<br>磚紅 `#a7351d`<br>深藍 `#275878` | 廣告、海報、動作高潮 |
| **`grounded-daylight`**<br>自然日光 | 冷暖自然光、乾淨的剪影、留白較多、特效最少 | 米白 `#f6f2e7`<br>赭橘 `#a24821`<br>鋼藍 `#285c75` | 日常動作、遊戲角色、教學訓練 |

色碼是網頁、App 和簡報等版面的預設值；插畫的配色會依主題與光線調整。

想看實際效果，可以比較這三個範例：[web.html](demos/web.html)（`arena-noir`）、[poster.html](demos/poster.html)（`pulp-kinetic`）、[deck.html](demos/deck.html)（`grounded-daylight`）。

可以在需求中直接指定，例如「用 `pulp-kinetic` 變體做一張活動海報」。直接執行腳本時，修改輸入 JSON 的 `variant` 欄位即可。完整規則見 [visual-dna.md](references/visual-dna.md)。

## 安裝

把整個 repo clone 到 Agent 的 Skills 目錄。以 Claude Code 為例：

```bash
git clone https://github.com/ctkuo0418/American-Action-Comic.git ~/.claude/skills/american-action-comic
```

其他支援 `SKILL.md` 的 Agent，請放到它指定的 Skills 目錄。請保留完整的資料夾結構，不要只複製 `SKILL.md`。

## 使用方式

安裝後直接向 Agent 描述需求，例如：

- 「用美式動作漫畫風格，做一個越野接力賽的活動網站」
- 「把這份簡報大綱做成美式漫畫風格的投影片」
- 「幫這支 15 秒短片規劃動態分鏡」

預設流程是先探索六個設計方向，再挑出三個供你選擇，選定後才製作。這些方向會依你的主題發想，構圖、字體和光線各有不同，不限於上面三種變體。如果想跳過選擇，請直接說明要立即執行。

## 支援的媒介

| 媒介 | 產出 | 設計指南 |
|---|---|---|
| 網站 | 單檔 HTML | [web-design.md](references/web-design.md) |
| App UI／原型 | 可互動的 HTML 原型 | [app-design.md](references/app-design.md) |
| 插畫／海報 | 生圖 prompt、HTML 海報 | [prompt-playbook.md](references/prompt-playbook.md) |
| 影片／動態 | 分鏡 prompt、無聲 MP4 動態分鏡 | [motion-grammar.md](references/motion-grammar.md) |
| 遊戲美術 | 素材製作清單、素材檢查、atlas 打包 | [game-art.md](references/game-art.md) |
| 簡報 | HTML deck、可編輯的 PPTX 草稿 | [presentation-design.md](references/presentation-design.md) |
| 資訊圖表 | 單檔 HTML | [infographic-design.md](references/infographic-design.md) |

腳本只會編譯 prompt 和版面，不會自己生成圖片或影片。生成圖片或影片需要 Agent 另外具備對應的工具。

## 範例

[`demos/`](demos/) 收錄以虛構主題 Ridge Relay 製作的範例。HTML 都是單檔，下載後用瀏覽器開啟即可，不需要網路。

| 類型 | 檔案 |
|---|---|
| 網站、App、海報 | [web.html](demos/web.html)、[app.html](demos/app.html)、[poster.html](demos/poster.html) |
| 簡報 | [deck.html](demos/deck.html)、[ridge-relay-demo.pptx](demos/ridge-relay-demo.pptx) |
| 資訊圖表 | [infographic.html](demos/infographic.html) |
| 動態分鏡 | [animatic.mp4](demos/animatic.mp4) |

![PPTX 範例封面](demos/pptx-preview/slide-01.png)

## 直接執行腳本

### 環境需求

- Python 3.10 以上
- Pillow：處理圖片與素材
- Playwright 和 Chromium：在瀏覽器中檢查版面（選用）
- FFmpeg／FFprobe：影像量測與動態分鏡（選用）
- Node.js 和 `@oai/artifact-tool`：輸出原生 PPTX（選用）。這個工具由 ChatGPT／Codex 的相容環境提供；沒有的話，可以改用 HTML deck 再列印成 PDF。

以下指令都在 repo 根目錄執行：

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium   # 只有瀏覽器檢查需要
```

### 產生 HTML

`web` 可以換成 `app`、`deck`、`infographic` 或 `poster`：

```bash
python3 scripts/build_layout.py assets/examples/web.json --out /tmp/comic-web.html
```

### 檢查 HTML

```bash
python3 scripts/lint_static.py /tmp/comic-web.html --out /tmp/comic-static.json
python3 scripts/audit_layout.py /tmp/comic-web.html --out /tmp/comic-qa   # 需要 Chromium
```

### 其他產出

```bash
python3 scripts/build_image.py assets/example-image-brief.json --out /tmp/image-prompt.json
python3 scripts/build_shots.py assets/example-shot-plan.json --out /tmp/shot-prompts.json
python3 scripts/build_game_pack.py assets/examples/game.json --out /tmp/game-pack.json
python3 scripts/render_animatic.py assets/examples/animatic.json --out /tmp/animatic.mp4
node scripts/build_pptx.mjs assets/examples/deck.json /tmp/ridge.pptx /tmp/ridge-previews
```

## 專案結構

```text
SKILL.md        Agent 的進入點與工作流程
references/     視覺規則、各媒介指南與審查標準
assets/         設計 token、風格設定、CSS 與輸入範例
scripts/        產生與檢查用的腳本
demos/          範例輸出
tests/          自動測試
test-results/   測試紀錄
```

## 測試與已知限制

```bash
python3 -m unittest discover -s tests -v
```

共有 17 個測試，缺少選用工具時會略過相關項目。完整紀錄見 [coverage.md](test-results/coverage.md)。

- HTML 範例只通過靜態檢查和 JavaScript 邏輯測試，尚未在真實瀏覽器中驗證版面與互動。
- `animatic.mp4` 是由靜態畫面製作的無聲動態分鏡，不是完整的人物動畫。
- 遊戲範例只有素材製作清單，不含完成的遊戲素材。
- PPTX 範例是三頁可編輯草稿，正式使用前仍需依實際需求調整。
- 範例插畫的排線比目標風格細密。想更接近動畫感，請減少排線，保留大塊的賽璐璐陰影。

## 授權與素材

本專案採用 [Apache License 2.0](LICENSE)，但不包含 `assets/reference-board.jpg`。

這張圖擷取自參考影片，只用於說明風格分析，不是本專案的原創素材。請勿再散布、用於作品，或上傳到生圖工具。創作時請使用自己的素材，或生成新的原創素材。
