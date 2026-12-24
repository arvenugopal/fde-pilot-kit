FROM ubuntu AS base
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

FROM base
USER 10001
HEALTHCHECK CMD ["true"]
CMD ["true"]
