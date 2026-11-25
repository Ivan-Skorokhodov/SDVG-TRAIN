ARG NODE_IMAGE
FROM ${NODE_IMAGE}
RUN install -d -o node -g node /work/medusa
WORKDIR /work/medusa
COPY --chown=node:node . .
USER node
ENV CI=1 MEDUSA_DISABLE_TELEMETRY=1 TURBO_TELEMETRY_DISABLED=1 YARN_CHECKSUM_BEHAVIOR=throw
RUN node .yarn/releases/yarn-4.18.1.cjs install --immutable
