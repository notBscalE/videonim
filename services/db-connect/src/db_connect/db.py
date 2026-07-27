"""MySQL async connection pool and idempotent schema creation."""

import aiomysql

from db_connect.config import Settings


async def create_pool(settings: Settings) -> aiomysql.Pool:
    return await aiomysql.create_pool(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        db=settings.db_name,
        charset="utf8mb4",
        minsize=1,
        maxsize=10,
        autocommit=True,
    )


async def ensure_schema(pool: aiomysql.Pool) -> None:
    """Create the two tables if they do not exist (mirrors db/init.sql)."""
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id            BIGINT       NOT NULL AUTO_INCREMENT,
                    username      VARCHAR(50)  NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (id),
                    UNIQUE KEY uq_users_username (username)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
            """)
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS links (
                    id         BIGINT       NOT NULL AUTO_INCREMENT,
                    user_id    BIGINT       NOT NULL,
                    url        VARCHAR(512) NOT NULL,
                    embed_url  VARCHAR(512) NOT NULL,
                    author     VARCHAR(50)  NOT NULL,
                    tweet_id   VARCHAR(32)  NOT NULL,
                    tags       JSON         NOT NULL,
                    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (id),
                    KEY ix_links_user_id (user_id),
                    KEY ix_links_user_author (user_id, author),
                    UNIQUE KEY uq_links_user_tweet (user_id, tweet_id),
                    CONSTRAINT fk_links_user
                        FOREIGN KEY (user_id) REFERENCES users (id)
                        ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
            """)
