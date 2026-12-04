DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS ratings;
DROP TABLE IF EXISTS book_ratings;

CREATE TABLE user (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    volume_id CHAR NOT NULL,
    author_id INTEGER NOT NULL,
    author_name CHAR NOT NULL,
    created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    body TEXT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES user (user_id)
);

CREATE TABLE book_ratings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ratings TEXT,
    users_who_have_set_ratings TEXT,
    volume_id TEXT NOT NULL UNIQUE
);

CREATE TABLE ratings(
    user_id INTEGER NOT NULL,
    volume_id TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating >= 0 AND rating <= 5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, volume_id),
    FOREIGN KEY (user_id) REFERENCES user (user_id) ON DELETE CASCADE
)