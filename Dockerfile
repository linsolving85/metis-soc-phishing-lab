# METIS Linux 主機關卡：釣魚郵件鑑識與網域封鎖。平台會讓容器保持運作，所以不需要 CMD。
FROM debian:stable-slim

RUN apt-get update && apt-get install -y --no-install-recommends less nano \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd soc \
    && useradd -m -s /bin/bash -G soc student \
    && echo 'cd ~' >> /home/student/.bashrc \
    && echo 'cat ~/banner.txt' >> /home/student/.bashrc

# 開場畫面、調查清單、告警、受害者信箱、Proxy 與 M365 稽核日誌
COPY --chown=student:student --chmod=0644 home/banner.txt home/notes.txt home/alert home/guide1 home/guide2 home/guide3 home/guide4 home/guide5 /home/student/
COPY --chown=student:student --chmod=0600 home/mbox /home/student/mbox
COPY --chown=student:student --chmod=0644 home/logs/proxy.log home/logs/m365_audit.log /home/student/logs/
RUN chown student:student /home/student/logs && chmod 0755 /home/student/logs

# 公司 Proxy 的封鎖清單：soc 群組可以改（不需要 sudo）
COPY --chown=root:soc --chmod=0664 etc/blocked.txt /etc/squid/blocked.txt

