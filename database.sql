

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    private_account BOOLEAN
);

CREATE TABLE recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    ingredients TEXT,
    instructions TEXT,
    rating INTEGER CHECK(rating BETWEEN 0 AND 5),
    user_id INTEGER,
    status TEXT DEFAULT 'a valider' CHECK(status IN ('a valider', 'a modifier', 'valide', 'refuse')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE recipe_statuses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('a valider', 'a modifier', 'valide', 'refuse')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
);