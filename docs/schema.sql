-- Yusuf News PostgreSQL schema (draft, not applied anywhere). Target: Neon free (1 GB).
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE TABLE countries(code text PRIMARY KEY, name_ar text NOT NULL, name_en text NOT NULL);
CREATE TABLE categories(id serial PRIMARY KEY, slug text UNIQUE NOT NULL, name_ar text NOT NULL, name_en text NOT NULL,
  parent_id int REFERENCES categories(id) ON DELETE SET NULL, is_custom boolean NOT NULL DEFAULT false, sort int NOT NULL DEFAULT 0);
CREATE TABLE sources(id serial PRIMARY KEY, slug text UNIQUE NOT NULL, name_ar text, name_en text NOT NULL,
  website_url text NOT NULL, endpoint_url text NOT NULL UNIQUE, country_code text REFERENCES countries(code),
  default_category_id int REFERENCES categories(id), language text NOT NULL CHECK (language IN ('ar','en')),
  source_type text NOT NULL CHECK (source_type IN ('rss','atom','api','dataset','official')),
  interval_minutes int NOT NULL DEFAULT 30 CHECK (interval_minutes>=5), enabled boolean NOT NULL DEFAULT false,
  reliability text NOT NULL DEFAULT 'unrated' CHECK (reliability IN ('unrated','low','medium','high')),
  robots_ok boolean, terms_reviewed_at timestamptz, last_sync_at timestamptz, last_success_at timestamptz,
  last_error text, consecutive_failures int NOT NULL DEFAULT 0, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE story_groups(id bigserial PRIMARY KEY, headline_article_id bigint, created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE articles(id bigserial PRIMARY KEY, source_id int NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  url text NOT NULL, url_norm text NOT NULL UNIQUE, title text NOT NULL, summary text, image_url text, language text NOT NULL,
  published_at timestamptz NOT NULL, collected_at timestamptz NOT NULL DEFAULT now(), country_code text REFERENCES countries(code),
  category_id int REFERENCES categories(id), fingerprint text, story_group_id bigint REFERENCES story_groups(id) ON DELETE SET NULL,
  status text NOT NULL DEFAULT 'visible' CHECK (status IN ('visible','hidden','rejected')), featured boolean NOT NULL DEFAULT false,
  breaking boolean NOT NULL DEFAULT false, views int NOT NULL DEFAULT 0,
  tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(title,'')||' '||coalesce(summary,''))) STORED,
  CHECK (published_at <= collected_at + interval '1 hour'));
ALTER TABLE story_groups ADD FOREIGN KEY (headline_article_id) REFERENCES articles(id) ON DELETE SET NULL;
CREATE INDEX articles_pub ON articles(published_at DESC); CREATE INDEX articles_cat ON articles(category_id, published_at DESC);
CREATE INDEX articles_country ON articles(country_code, published_at DESC); CREATE INDEX articles_group ON articles(story_group_id);
CREATE INDEX articles_tsv ON articles USING gin(tsv); CREATE INDEX articles_title_trgm ON articles USING gin(title gin_trgm_ops);
CREATE TABLE tags(id serial PRIMARY KEY, name text UNIQUE NOT NULL);
CREATE TABLE article_tags(article_id bigint REFERENCES articles(id) ON DELETE CASCADE, tag_id int REFERENCES tags(id) ON DELETE CASCADE, PRIMARY KEY(article_id, tag_id));
CREATE TABLE article_relationships(article_id bigint REFERENCES articles(id) ON DELETE CASCADE, related_id bigint REFERENCES articles(id) ON DELETE CASCADE,
  kind text NOT NULL CHECK (kind IN ('duplicate','related')), score real, PRIMARY KEY(article_id, related_id), CHECK (article_id<>related_id));
CREATE TABLE roles(id serial PRIMARY KEY, name text UNIQUE NOT NULL, permissions jsonb NOT NULL DEFAULT '[]');
CREATE TABLE users(id bigserial PRIMARY KEY, email text UNIQUE NOT NULL, password_hash text NOT NULL,
  role_id int REFERENCES roles(id), suspended boolean NOT NULL DEFAULT false, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE user_preferences(user_id bigint PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, language text DEFAULT 'ar', theme text DEFAULT 'light',
  countries text[] NOT NULL DEFAULT '{}', categories text[] NOT NULL DEFAULT '{}', hidden_categories text[] NOT NULL DEFAULT '{}',
  followed_sources int[] NOT NULL DEFAULT '{}', keywords text[] NOT NULL DEFAULT '{}', sort text DEFAULT 'new', notify jsonb NOT NULL DEFAULT '{}');
CREATE TABLE saved_articles(user_id bigint REFERENCES users(id) ON DELETE CASCADE, article_id bigint REFERENCES articles(id) ON DELETE CASCADE, saved_at timestamptz DEFAULT now(), PRIMARY KEY(user_id, article_id));
CREATE TABLE sync_jobs(id bigserial PRIMARY KEY, started_at timestamptz NOT NULL DEFAULT now(), finished_at timestamptz, trigger text NOT NULL CHECK (trigger IN ('schedule','manual','retry')),
  status text NOT NULL DEFAULT 'running' CHECK (status IN ('running','ok','partial','failed','paused')));
CREATE TABLE sync_logs(id bigserial PRIMARY KEY, job_id bigint REFERENCES sync_jobs(id) ON DELETE CASCADE, source_id int REFERENCES sources(id) ON DELETE CASCADE,
  ok boolean NOT NULL, items_found int NOT NULL DEFAULT 0, items_new int NOT NULL DEFAULT 0, duration_ms int, error text, at timestamptz NOT NULL DEFAULT now());
CREATE TABLE notifications(id bigserial PRIMARY KEY, user_id bigint REFERENCES users(id) ON DELETE CASCADE, story_group_id bigint, article_id bigint REFERENCES articles(id) ON DELETE CASCADE,
  kind text NOT NULL, sent_at timestamptz, UNIQUE (user_id, story_group_id, kind));  -- one notification per story per user
CREATE TABLE system_settings(key text PRIMARY KEY, value jsonb NOT NULL, updated_at timestamptz NOT NULL DEFAULT now());
