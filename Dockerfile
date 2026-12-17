FROM node:24-bookworm-slim AS frontend-build
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/src ./src
COPY frontend/public ./public
ENV VITE_PUBLIC_DEMO=true
RUN npm run build

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TRACKER_DATABASE_URL=sqlite:////data/internship_demo.db
WORKDIR /srv/backend
COPY backend/requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY backend/migrations ./migrations
COPY backend/alembic.ini ./
COPY --from=frontend-build /build/dist /srv/frontend/dist
COPY deploy/cloud-start.sh /srv/cloud-start.sh
RUN mkdir -p /data
EXPOSE 8080
CMD ["/bin/sh", "/srv/cloud-start.sh"]
