# metis-soc-phishing-lab

[METIS](https://github.com/codedriven101/metis) 的「Linux 主機」關卡：**SOC 事件應變：釣魚郵件鑑識與網域封鎖**。

學生扮演到場的 SOC 人員，從一則 SIEM 告警開始，用真實的 Linux 指令依序查出原因（釣魚信）、找出其他受害者、追查攻擊者做了什麼，最後在網頁版的公司 Proxy 管理後台封鎖假網域，並把後續處置交接給 IT。

- 第 1～3 題在 Linux 主機用真實指令：`ls`、`cd`、`cat`、`less`、`grep`，沒有自製腳本，也不需要 sudo。
- 第 4 題在「網站」目標操作仿企業 Proxy（Squid）管理後台，由網頁伺服器檢查封鎖設定是否正確，全部正確才顯示答案。
- Flag 格式統一為 `metis{<base64>}`。
- 網域使用保留網域 `.example`，攻擊者網域為仿冒字 `mlcrosoft.example`（l 不是 i），不對應任何真實品牌。
- 角色以組員命名：SOC 主管 Cho、IT 服務台 Patty、受害者 Martina、點了連結的 Ray、同事 Kris、人資部無名小宅。

## 映像

```
ghcr.io/linsolving85/metis-soc-phishing-lab:v1.6.0        # Linux 主機（第 1～3 題）
ghcr.io/linsolving85/metis-soc-phishing-lab-web:v1.6.0    # 網站：Proxy 管理後台（第 4 題）
```

推 `v*` tag 時由 GitHub Actions（`.github/workflows/build-image.yml`）同時建置兩個映像並推到 ghcr，job summary 會印出含 `@sha256:` 的完整名稱。兩個套件的可見度都需設為 Public。

## 在關卡編輯器怎麼填

| 欄位 | 填什麼 |
|---|---|
| 標題 | SOC 事件應變：釣魚郵件鑑識與網域封鎖 |
| 難度／預估時間 | 簡單／20m |
| 標籤 | linux, soc, phishing, incident-response |
| 目標 1 → 主機名稱／類型 | phishing-lab／Linux 主機 |
| 目標 1 → 映像 | ghcr.io/linsolving85/metis-soc-phishing-lab:v1.6.0 |
| 目標 1 → 登入使用者／shell | student／/bin/bash |
| 目標 1 → 允許 sudo／SUID 提權 | 不勾 |
| 目標 2 → 主機名稱／類型 | proxy-admin／網站 |
| 目標 2 → 映像／網站 port | ghcr.io/linsolving85/metis-soc-phishing-lab-web:v1.6.0／80 |
| 提供攻擊機終端機 | 不勾 |
| 地圖 | 自訂地圖 32 × 20：大廳 → 業務部 → SOC 鑑識室 → 機房 |

題目共四題，依序作答，每題配分 25，答案都不要勾「忽略大小寫」。

### 第 1 題：查原因：帳號為什麼被盜？

- 綁定：門 e1（業務部通往 SOC 鑑識室）
- 題目說明：SIEM 告警 student 的帳號被境外 IP 登入，原因不明。到業務部他的電腦開啟終端機，依序輸入 cat alert、grep From mbox、cat guide1，找出可疑的那封信。接著打 less mbox 進入閱讀模式，用剛剛查到的可疑寄件地址搜尋：輸入 /bounce-7731 按 Enter 跳到那封信，看完按 q 回到指令列，再打 cat guide2 對照。答案在可疑的連結裡，到檔案櫃窄道盡頭的門前作答。
- 答案：`metis{c3BvdF90aGVfZmFrZV9saW5r}`
- 提示 1（扣 0.1）：照打 grep From mbox，再 cat guide1 對照：第 3 封的兩個寄件地址不一樣。
- 提示 2（扣 0.3）：less mbox 進去後打 /bounce-7731 按 Enter，會跳到釣魚信。連結畫面寫 microsoft，href 實際連到 mlcrosoft，答案在 href 網址 rid= 後面。

### 第 2 題：找受害者：還有誰中招？

- 綁定：門 e2（SOC 鑑識室通往機房）
- 題目說明：釣魚信寄給了整個業務部，有人只是點開，有人卻真的輸入了帳密。到 SOC 鑑識室的電腦開啟終端機，從 logs 資料夾的 Proxy 日誌找出除了 student 之外，還有誰把帳密送到假網域。查完用 cat ~/guide3 對照判讀，到 SOC 左下的門前作答。
- 答案：`metis{cHJveHlfdmljdGltX2ZvdW5k}`
- 提示 1（扣 0.1）：送出帳密的網頁請求叫 POST。進入 logs 資料夾後用 grep 搜 POST，檔名打 * 代表搜所有檔案。注意 POST 和 * 中間要空一格。
- 提示 2（扣 0.3）：照打 cd logs，再打 grep POST *。答案在 martina.huang 那行 sid= 後面。

### 第 3 題：追查攻擊者：登入後做了什麼？

- 綁定：機房作答電腦（q3）
- 題目說明：告警裡有攻擊者的境外 IP。到機房的電腦開啟終端機，用這個 IP 搜 logs 資料夾裡的稽核日誌，找出他登入後做了什麼。除了偷檔案，他還設了一樣東西，答案在那一行。查完用 cat ~/guide4 對照判讀，到機房作答電腦作答。
- 答案：`metis{YXR0YWNrZXJfbWFpbF9ydWxl}`
- 提示 1（扣 0.1）：告警裡的境外 IP 是 198.51.100.200。進入 logs 資料夾後用 grep 搜這個 IP，只打前面的 198.51 就夠了，後面空一格再打 *。
- 提示 2（扣 0.3）：照打 cd logs，再打 grep 198.51 *。答案在 New-InboxRule（轉寄規則）那行 id= 後面。

### 第 4 題：封鎖：讓全公司連不到假網域

- 綁定：機房最深處的作答電腦（q4）
- 題目說明：最後一步：圍堵。SOC 主管 Cho 已核准封鎖。按 TAB 打開隨身工具裡的「Proxy 管理後台」，把攻擊者的網域加進封鎖清單，可以先用「連線測試」確認，再按「套用設定」。系統會檢查有沒有封對、有沒有誤封正常網域，全部正確才會完成變更單，答案就是變更單編號。到機房最深處的作答電腦作答。
- 答案：`metis{cHJveHlfcnVsZV9hcHBsaWVk}`
- 提示 1（扣 0.1）：要封的是第 1～3 關一直出現的假網域，注意是 mlcrosoft（小寫 L），不是 microsoft。
- 提示 2（扣 0.3）：在「新增封鎖」輸入 mlcrosoft.example，勾選「包含子網域」，按加入清單，再按套用設定。

## 映像裡有什麼

| 路徑 | 擁有者／權限 | 用途 |
|---|---|---|
| `/home/student/banner.txt` | student / 644 | 開終端機時顯示的星號信封與魚 |
| `/home/student/notes.txt` | student / 644 | 調查清單與常用指令表 |
| `/home/student/alert` | student / 644 | SIEM 告警（第 1 題起點） |
| `/home/student/mbox` | student / 600 | 受害者信箱，5 封信，09:03 那封是釣魚信（第 1 題） |
| `/home/student/logs/proxy.log` | student / 644 | Proxy 日誌（第 2 題） |
| `/home/student/logs/m365_audit.log` | student / 644 | Microsoft 365 稽核日誌（第 3 題） |
| `/home/student/guide1`～`guide4` | student / 644 | 查完後對照用的判讀指南，不含答案 |
| `web/app.py`（網站映像） | — | Proxy 管理後台，只用 Python 標準函式庫；答案只在設定通過檢查後才由伺服器送出（第 4 題） |

- 沒有 CMD：METIS 的 Linux 主機目標會讓容器保持運作（keep_alive），映像自己的 CMD／ENTRYPOINT 不會執行。
- 以 `debian:stable-slim` 為基底，內含 `/bin/sh`、`sleep`、登入使用者 student 與 `/bin/bash`。
- 設定 `LANG=C.UTF-8`，less 才能正常顯示中文信件；`.bashrc` 關閉貼上模式，避免貼上指令時多出 `200~`。

## 與真實環境的差異

指令與用法都和實務相同，簡化的只有日誌格式：

- 信箱：真實 mbox 格式；`X-Mailer: gophish` 與連結的 `?rid=` 是 Gophish 真實特徵，拿掉部分標頭。
- Proxy 日誌：欄位內容與 Squid 相同，但真實 Squid 用 UNIX 時間戳、欄位更多。
- Microsoft 365 稽核日誌：事件名稱是真實名稱，真實匯出為 CSV 或 JSON。
- Proxy 管理後台：規則寫法採 Squid `dstdomain`（開頭「.」包含子網域）；企業 Proxy 與防火牆多以網頁後台管理，套用時對應 `squid -k parse` 檢查與 `squid -k reconfigure` 生效。

## 本機確認

```
docker build -t phishing-lab:dev .
docker run --rm -it -u student -w /home/student phishing-lab:dev bash

docker build -t phishing-web:dev web
docker run --rm -p 8080:80 phishing-web:dev     # 瀏覽 http://localhost:8080
```

## 參考解法

```
cat notes.txt
cat alert
grep From mbox
cat guide1
less mbox               # 進去後打 /bounce-7731 按 Enter，看完按 q
cat guide2              # 第 1 題
cd logs
grep POST *
cat ~/guide3            # 第 2 題（grep mlcrosoft proxy.log 可看到 Ray 只有 GET）
cd logs
grep 198.51 *
cat ~/guide4            # 第 3 題
# 第 4 題：TAB → Proxy 管理後台 → 新增 mlcrosoft.example（勾包含子網域）→ 套用設定
```

## 改成新版本

1. 修改 `home/` 或 `web/` 裡的檔案，新增檔案要記得在 `Dockerfile` 的 `COPY` 加上。
2. `git add -A`、`git commit`、`git push origin main`。
3. 推一個新 tag（例如 `v1.6.1`），等 GitHub Actions 建置完成。
4. 把編輯器兩個目標的映像都改成新 tag，重新自動檢查與試玩。
