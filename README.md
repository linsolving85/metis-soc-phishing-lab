# metis-soc-phishing-lab

METIS「Linux 主機」關卡：SOC 事件應變：釣魚郵件鑑識與網域封鎖（初學者友善版，10 分鐘）。

學生扮演到場的 SOC：一開始只知道「帳號被盜、資料外傳」，依序查出原因是釣魚信、找出其他受害者、用攻擊者 IP 追查雲端稽核日誌（下載檔案、匿名分享、轉寄規則），最後在公司 Proxy 封鎖釣魚網域。
notes.txt 只給第 1 關的照打指令，2～4 關的線索放在地圖各房間的便條紙，過門才看得到。每個指令都在 16 個字元內，全部是真實 Linux 指令，沒有自製腳本、不需要 sudo。Flag 格式統一為 `metis{<base64>}`。
網域都用保留的 `.example`（攻擊者用的是仿冒字 `mlcrosoft.example`，l 不是 i）。

## 映像
`ghcr.io/linsolving85/metis-soc-phishing-lab:v1.0.0`

推 `v*` tag 時由 GitHub Actions 建置並推到 ghcr。完成後把套件可見度設成 Public。

## 在關卡編輯器怎麼填

| 欄位 | 填什麼 |
|---|---|
| 標題 | SOC 事件應變：釣魚郵件鑑識與網域封鎖 |
| 難度／預估時間 | 簡單／10m |
| 標籤 | `linux, soc, phishing, incident-response` |
| 目標 → 類型 | Linux 主機 |
| 登入使用者／shell | student／/bin/bash |
| 允許 sudo／SUID 提權 | 不勾 |
| 提供攻擊機終端機 | 不勾 |

### 第 1 題：查原因（配分 25）
- 地圖：業務部受害者電腦（開啟入口）→ 門 e1 作答
- 說明：SIEM 告警 student 的帳號被陌生 IP 登入並外傳資料，原因未知。查看告警與他的信箱，找出帳號被盜的原因，答案在可疑的連結裡。
- 答案：`metis{c3BvdF90aGVfZmFrZV9saW5r}`
- 提示 1（0.1）：`grep From mbox`，第 3 封顯示「公司 IT」，實際卻從 mlcrosoft 寄出。
- 提示 2（0.3）：`grep http mbox`，表面寫 microsoft、實際連到 mlcrosoft 的連結裡有答案。

### 第 2 題：找受害者（配分 25）
- 地圖：SOC 電腦（開啟入口）→ 門 e2 作答
- 說明：釣魚信寄給了整個業務部。從 Proxy 日誌找出除了 student 之外，還有誰把帳密送到假網域，答案在那筆紀錄裡。
- 答案：`metis{cHJveHlfdmljdGltX2ZvdW5k}`
- 提示 1（0.1）：`cd logs` 再 `grep POST *`，POST 代表有送出資料。
- 提示 2（0.3）：看送到 login.mlcrosoft.example 的 POST，student 以外的那一行。

### 第 3 題：追查攻擊者（配分 25）
- 地圖：機房主控台（開啟入口）→ 機房作答電腦 q3
- 說明：拿告警裡的境外 IP 去搜 Microsoft 365 稽核日誌，找出攻擊者登入後做了哪些事。除了偷檔案，他還設了一樣東西，答案在那一行。
- 答案：`metis{YXR0YWNrZXJfbWFpbF9ydWxl}`
- 提示 1（0.1）：`cd logs` 再 `grep 198.51 *`，列出這個 IP 的所有動作。
- 提示 2（0.3）：看 New-InboxRule 那一行：攻擊者把所有來信轉寄到外部，這是商業郵件詐騙（BEC）常見手法。

### 第 4 題：封鎖網域（配分 25）
- 地圖：機房主控台（開啟入口）→ 機房作答電腦 q4
- 說明：把假網域加進公司 Proxy 的封鎖清單 `/etc/squid/blocked.txt`，讓全公司都連不到。答案在清單開頭的變更單編號。
- 答案：`metis{cHJveHlfYmxvY2tsaXN0}`
- 提示 1（0.1）：`cd /etc/squid` 再 `nano blocked.txt`，照其他行的格式在最下面加 `.mlcrosoft.example`。
- 提示 2（0.3）：Ctrl+O、Enter 存檔，Ctrl+X 離開，再 `cat blocked.txt` 確認。

## 地圖（自訂 32 × 20）
版面在 `map-layout.txt`：大廳 → 業務部（q1）→ 門 e1 → SOC（q2）→ 門 e2 → 機房（q3、q4）。操作：方向鍵走動、E 開門／互動。

## 映像裡有什麼
| 路徑 | 擁有者／權限 | 用途 |
|---|---|---|
| `~/banner.txt`、`~/notes.txt` | student / 644 | 星號開場畫面、調查清單 |
| `~/alert` | student / 644 | SIEM 告警（第 1 題起點） |
| `~/mbox` | student / 600 | 受害者信箱，3 封信（第 1 題） |
| `~/logs/proxy.log` | student / 644 | Proxy 日誌（第 2 題） |
| `~/logs/m365_audit.log` | student / 644 | Microsoft 365 稽核日誌匯出（第 3 題） |
| `/etc/squid/blocked.txt` | root:soc / 664 | Proxy 封鎖清單，student 在 soc 群組可修改（第 4 題） |

## 與真實環境的差異（教學簡化說明）
- 指令：`ls`、`cd`、`cat`、`grep`、`nano` 全部是 Linux 內建的真實指令，用法與實務相同，沒有自製腳本或別名。
- 信件：`mbox` 是真實信件格式，`X-Mailer: gophish` 與連結的 `?rid=` 是 Gophish 真實特徵；為了好讀拿掉部分標頭。
- Proxy 日誌：欄位內容與 Squid 相同，但真實 Squid 使用 UNIX 時間戳且欄位更多，這裡簡化為好讀格式。
- M365 稽核日誌：事件名稱（UserLoggedIn、FileDownloaded、AnonymousLinkCreated、New-InboxRule）是真實名稱；真實匯出為 CSV 或 JSON，這裡改成一行一筆。
- 封鎖清單：`dstdomain` 與開頭「.」的寫法是 Squid 真實設定；實務上改完還要執行 `squid -k reconfigure` 並走變更管理，關卡未安裝 Squid 故省略。
- 實務上大型 SOC 多在 SIEM（Splunk、Microsoft Sentinel）查詢，匯出日誌後用 grep 篩選的觀念相同。

## 參考解法（約 10 分鐘）
```
cat notes.txt
cat alert
grep From mbox
cat guide1
tail mbox
cat guide2              # metis{c3BvdF90aGVfZmFrZV9saW5r}
cd logs
grep POST *
cat ~/guide3            # amy.chen 那行 → metis{cHJveHlfdmljdGltX2ZvdW5k}
cd logs
grep 198.51 *
cat ~/guide4            # New-InboxRule 那行 → metis{YXR0YWNrZXJfbWFpbF9ydWxl}
cd /etc/squid
nano blocked.txt        # 加 .mlcrosoft.example
cat blocked.txt
cat ~/guide5            # metis{cHJveHlfYmxvY2tsaXN0}
```
平台只檢查答案，無法確認學生真的改了封鎖清單；第 4 題的答案放在清單裡，學生打開檔案時會一起看到。
