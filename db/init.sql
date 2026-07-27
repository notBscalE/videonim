-- Reference schema for Videonim (also used to bootstrap the local MySQL
-- container on first start). The backend additionally ensures these tables
-- exist on startup, so this file is primarily documentation + EC2 bootstrap.
--
-- Two tables only: `users` and `links`, linked by a foreign key.

-- Isolated database used by the automated test suite (kept separate from the
-- real `videonim` data). The app user is granted access so tests can run as it.
CREATE DATABASE IF NOT EXISTS videonim_test
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
GRANT ALL PRIVILEGES ON videonim_test.* TO 'videonim'@'%';
FLUSH PRIVILEGES;

CREATE TABLE IF NOT EXISTS users (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    username      VARCHAR(50)  NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS links (
    id         BIGINT      NOT NULL AUTO_INCREMENT,
    user_id    BIGINT      NOT NULL,
    url        VARCHAR(512) NOT NULL,
    embed_url  VARCHAR(512) NOT NULL,   -- canonical /video/1 URL returned by video-search
    author     VARCHAR(50)  NOT NULL,   -- parsed from the URL, lowercased
    tweet_id   VARCHAR(32)  NOT NULL,
    tags       JSON         NOT NULL,   -- array of tag strings
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY ix_links_user_id (user_id),
    KEY ix_links_user_author (user_id, author),
    -- A user cannot save the same video (tweet) to their board twice.
    UNIQUE KEY uq_links_user_tweet (user_id, tweet_id),
    CONSTRAINT fk_links_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
