CREATE TABLE IF NOT EXISTS opens (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token TEXT NOT NULL,
  campaign_idx INTEGER,
  email TEXT,
  ip TEXT,
  user_agent TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_opens_token ON opens(token);
CREATE INDEX IF NOT EXISTS idx_opens_email ON opens(email);
CREATE INDEX IF NOT EXISTS idx_opens_campaign ON opens(campaign_idx);
CREATE INDEX IF NOT EXISTS idx_opens_created_at ON opens(created_at);
