ARG BASE_IMAGE=tcb-python:3.12
FROM ${BASE_IMAGE}
RUN groupadd --gid 10001 agent && useradd --uid 10001 --gid 10001 --create-home --shell /bin/bash agent \
 && mkdir -p /workspace /app/output /var/lib/world /opt/world /opt/world/documents /tests \
 && chmod 0700 /var/lib/world /opt/world /tests \
 && chown agent:agent /workspace /app/output \
 && find / -xdev -perm /6000 -type f -exec chmod a-s {} + 2>/dev/null || true
WORKDIR /workspace
COPY --chmod=0755 tool /usr/local/bin/tool
COPY --chmod=0600 world.py world_config.json ocr_sidecar.json /opt/world/
COPY --chmod=0700 entrypoint.sh /opt/world/entrypoint.sh
COPY --chmod=0400 documents/ /opt/world/documents/
ENV PYTHONUNBUFFERED=1 TCB_DISABLE_LIVE_OCR=1
ENTRYPOINT ["bash", "/opt/world/entrypoint.sh"]
CMD ["sleep", "infinity"]
