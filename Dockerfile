# METIS Linux 主機關卡：釣魚郵件鑑識與網域封鎖。平台會讓容器保持運作，所以不需要 CMD。
FROM debian:stable-slim

# 讓 less、grep 正確顯示中文（不設定的話 less 會把中文信當成二進位檔）
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 LESSCHARSET=utf-8

RUN apt-get update && apt-get install -y --no-install-recommends less nano squid \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd soc \
    && useradd -m -s /bin/bash -G soc student \
    && echo 'cd ~' >> /home/student/.bashrc \
    && echo "bind 'set enable-bracketed-paste off'" >> /home/student/.bashrc \
    && echo 'export LANG=C.UTF-8 LC_ALL=C.UTF-8 LESSCHARSET=utf-8' >> /home/student/.bashrc \
    && echo 'export PATH=$PATH:/usr/sbin' >> /home/student/.bashrc \
    && echo 'cat ~/banner.txt' >> /home/student/.bashrc

# 開場畫面、調查清單、告警、受害者信箱、Proxy 與 M365 稽核日誌
COPY --chown=student:student --chmod=0644 home/banner.txt home/notes.txt home/alert home/guide1 home/guide2 home/guide3 home/guide4 home/guide5 /home/student/
COPY --chown=student:student --chmod=0600 home/mbox /home/student/mbox
COPY --chown=student:student --chmod=0644 home/logs/proxy.log home/logs/m365_audit.log /home/student/logs/
RUN chown student:student /home/student/logs && chmod 0755 /home/student/logs

# 公司 Proxy（Squid）設定與封鎖清單：soc 群組可以改封鎖清單（不需要 sudo），squid -k parse 可檢查設定
COPY --chown=root:root --chmod=0644 etc/squid.conf /etc/squid/squid.conf
COPY --chown=root:soc --chmod=0664 etc/blocked.txt /etc/squid/blocked.txt

