FROM php:8.4-cli

ENV UV_PYTHON_BIN_DIR=/usr/local/sbin PATH="/app/.venv/bin:$PATH"
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /uvx /bin/
WORKDIR /app
COPY src/light_cli_tool .
RUN uv sync --locked

WORKDIR /usr/src/myapp
COPY src/www .

EXPOSE 80
CMD ["php", "-S", "0.0.0.0:80"]

