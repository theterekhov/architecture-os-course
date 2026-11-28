# Docker: простое веб-приложение

В папке лежит статическая страница и Dockerfile на основе `nginx:1.27-alpine`. Конфиг nginx слушает порт 8080, страница копируется в `/usr/share/nginx/html`.

Сборка и запуск:

```bash
docker build -t os-web:1.0 .
docker run -d --name os-web -p 8085:8080 os-web:1.0
curl http://127.0.0.1:8085/
```

Контейнер отдаёт страницу с кодом 200, в браузере открывается `http://localhost:8085/`.

Смена порта: в `nginx.conf` заменил `listen 8080` на `listen 8081`, собрал образ `os-web:1.1` и запустил его на порту 8087. Страница открылась, после проверки вернул конфиг на 8080.

Docker Compose: файл `docker-compose.yml` поднимает два контейнера из одного образа на портах 8085 и 8086.

```bash
docker compose up -d
docker compose ps
docker compose down
```

Оба контейнера ответили кодом 200.

Файлы: `Dockerfile`, `nginx.conf`, `app/index.html`, `docker-compose.yml`.
