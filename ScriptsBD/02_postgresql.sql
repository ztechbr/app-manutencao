-- Maximo Lock · criação dos objetos do banco central (PostgreSQL)
-- Gerado em 15/12/2026 a partir dos modelos do servidor (backend/maximolock/infra/models_catalog.py e
-- models_cards.py, SQLAlchemy 2.1.9), que correspondem às migrations 0001 e 0002. Contém 22 tabelas e os índices.
-- Datas: UTC sem fuso (o app converte). JSON: texto. Identificadores: UUID em texto de 36 caracteres.
-- Sem dados: os usuários e cadastros entram pelo seed (MAXIMOLOCK_SEED_PASSWORD) e pela importação na administração web.
-- Versão para a migração futura (próximos passos da apresentação). NÃO é usada pelo código atual, que só fala SQLite
-- (ADR-025): para adotá-la será preciso trocar o driver e o tratamento de conexão (db.py) e testar. Não foi executado
-- em um servidor PostgreSQL. Sugestão: criar o banco com ENCODING 'UTF8'.

CREATE TABLE audit_events (
	id BIGSERIAL NOT NULL,
	resource_id VARCHAR(36) NOT NULL,
	actor_id VARCHAR(36),
	device_id VARCHAR(36),
	action VARCHAR(40) NOT NULL,
	before TEXT,
	after TEXT,
	reason VARCHAR(500),
	event_at VARCHAR(40),
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id)
);

CREATE INDEX ix_audit_events_resource_id ON audit_events (resource_id);

CREATE TABLE conflicts (
	id VARCHAR(36) NOT NULL,
	card_id VARCHAR(36) NOT NULL,
	event_id VARCHAR(36) NOT NULL,
	reason VARCHAR(40) NOT NULL,
	server_version INTEGER,
	client_base_version INTEGER NOT NULL,
	client_envelope TEXT NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	status VARCHAR(20) NOT NULL,
	decision VARCHAR(30),
	decision_reason VARCHAR(500),
	decided_by VARCHAR(36),
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	decided_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id)
);

CREATE INDEX ix_conflicts_card_id ON conflicts (card_id);

CREATE TABLE counters (
	name VARCHAR(40) NOT NULL,
	value BIGINT NOT NULL,
	PRIMARY KEY (name)
);

CREATE TABLE inbox (
	event_id VARCHAR(36) NOT NULL,
	content_hash VARCHAR(64) NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	result TEXT NOT NULL,
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (event_id)
);

CREATE TABLE quarantine (
	event_id VARCHAR(36) NOT NULL,
	reason VARCHAR(40) NOT NULL,
	envelope TEXT NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36),
	status VARCHAR(20) NOT NULL,
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (event_id)
);

CREATE TABLE sites (
	id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	name VARCHAR(120) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (code)
);

CREATE TABLE users (
	id VARCHAR(36) NOT NULL,
	login VARCHAR(60) NOT NULL,
	display_name VARCHAR(120) NOT NULL,
	password_hash VARCHAR(200) NOT NULL,
	role VARCHAR(20) NOT NULL,
	active BOOLEAN NOT NULL,
	failed_attempts INTEGER NOT NULL,
	locked_until TIMESTAMP WITHOUT TIME ZONE,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (login)
);

CREATE TABLE card_events (
	id VARCHAR(36) NOT NULL,
	card_id VARCHAR(36) NOT NULL,
	type VARCHAR(30) NOT NULL,
	base_version INTEGER NOT NULL,
	result_version INTEGER NOT NULL,
	occurred_at_raw VARCHAR(40) NOT NULL,
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36),
	channel VARCHAR(20) NOT NULL,
	payload TEXT NOT NULL,
	content_hash VARCHAR(64) NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(actor_id) REFERENCES users (id)
);

CREATE INDEX ix_card_events_seq ON card_events (seq);

CREATE INDEX ix_events_card_version ON card_events (card_id, result_version);

CREATE TABLE cards (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	card_type VARCHAR(20) NOT NULL,
	serial VARCHAR(40) NOT NULL,
	serie VARCHAR(20) NOT NULL,
	model VARCHAR(40) NOT NULL,
	prototype BOOLEAN NOT NULL,
	doc_state VARCHAR(30) NOT NULL,
	version INTEGER NOT NULL,
	opened_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	opened_at_raw VARCHAR(40) NOT NULL,
	tag_code VARCHAR(60) NOT NULL,
	tag_level VARCHAR(20),
	tag_id VARCHAR(36),
	department_label VARCHAR(160),
	snapshot TEXT NOT NULL,
	pending_fields TEXT NOT NULL,
	created_by VARCHAR(36) NOT NULL,
	source_channel VARCHAR(20) NOT NULL,
	clock_flag BOOLEAN NOT NULL,
	baixa_confirmada_em TIMESTAMP WITHOUT TIME ZONE,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_card_scope UNIQUE (site_id, card_type, serie, serial),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(created_by) REFERENCES users (id)
);

CREATE INDEX ix_cards_seq ON cards (seq);

CREATE INDEX ix_cards_state ON cards (doc_state);

CREATE INDEX ix_cards_tag ON cards (site_id, tag_code);

CREATE TABLE cost_centers (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	description VARCHAR(160) NOT NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, code),
	FOREIGN KEY(site_id) REFERENCES sites (id)
);

CREATE INDEX ix_cost_centers_seq ON cost_centers (seq);

CREATE TABLE devices (
	id VARCHAR(36) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	platform VARCHAR(20) NOT NULL,
	app_version VARCHAR(40),
	revoked BOOLEAN NOT NULL,
	last_contact_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE proposals (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	kind VARCHAR(20) NOT NULL,
	value VARCHAR(200) NOT NULL,
	details TEXT,
	created_by VARCHAR(36) NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	status VARCHAR(20) NOT NULL,
	official_id VARCHAR(36),
	decision_reason VARCHAR(500),
	decided_by VARCHAR(36),
	decided_at TIMESTAMP WITHOUT TIME ZONE,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(created_by) REFERENCES users (id),
	FOREIGN KEY(decided_by) REFERENCES users (id)
);

CREATE INDEX ix_proposals_seq ON proposals (seq);

CREATE TABLE recognition_jobs (
	id VARCHAR(36) NOT NULL,
	owner_id VARCHAR(36) NOT NULL,
	idempotency_key VARCHAR(64) NOT NULL,
	upload_key VARCHAR(80) NOT NULL,
	sha256 VARCHAR(64) NOT NULL,
	mime VARCHAR(40) NOT NULL,
	status VARCHAR(20) NOT NULL,
	model_version VARCHAR(80),
	result TEXT,
	error VARCHAR(80),
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	started_at TIMESTAMP WITHOUT TIME ZONE,
	finished_at TIMESTAMP WITHOUT TIME ZONE,
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_job_owner_key UNIQUE (owner_id, idempotency_key),
	FOREIGN KEY(owner_id) REFERENCES users (id)
);

CREATE INDEX ix_jobs_status ON recognition_jobs (status);

CREATE TABLE tag_targets (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	tag VARCHAR(60) NOT NULL,
	tag_search VARCHAR(60) NOT NULL,
	level VARCHAR(20),
	parent_id VARCHAR(36),
	description VARCHAR(200) NOT NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, tag_search),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(parent_id) REFERENCES tag_targets (id)
);

CREATE INDEX ix_tag_site_level ON tag_targets (site_id, level);

CREATE INDEX ix_tag_targets_parent_id ON tag_targets (parent_id);

CREATE INDEX ix_tag_targets_seq ON tag_targets (seq);

CREATE TABLE user_sites (
	user_id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	PRIMARY KEY (user_id, site_id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(site_id) REFERENCES sites (id)
);

CREATE TABLE auth_sessions (
	id VARCHAR(36) NOT NULL,
	token_hash VARCHAR(64) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	channel VARCHAR(20) NOT NULL,
	device_id VARCHAR(36),
	csrf_token VARCHAR(64) NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	revoked_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	UNIQUE (token_hash),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(device_id) REFERENCES devices (id)
);

CREATE TABLE departments (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	name VARCHAR(160) NOT NULL,
	cost_center_id VARCHAR(36),
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, code),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(cost_center_id) REFERENCES cost_centers (id)
);

CREATE INDEX ix_departments_seq ON departments (seq);

CREATE TABLE evidences (
	id VARCHAR(36) NOT NULL,
	card_id VARCHAR(36) NOT NULL,
	phase VARCHAR(10) NOT NULL,
	mime VARCHAR(40) NOT NULL,
	size INTEGER NOT NULL,
	sha256 VARCHAR(64) NOT NULL,
	storage_key VARCHAR(80) NOT NULL,
	key_version INTEGER NOT NULL,
	origin VARCHAR(20) NOT NULL,
	state VARCHAR(30) NOT NULL,
	uploaded_by VARCHAR(36) NOT NULL,
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(card_id) REFERENCES cards (id),
	FOREIGN KEY(uploaded_by) REFERENCES users (id)
);

CREATE INDEX ix_evidence_card_phase ON evidences (card_id, phase);

CREATE TABLE offline_grants (
	id VARCHAR(36) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36) NOT NULL,
	issued_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	revoked BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(device_id) REFERENCES devices (id)
);

CREATE TABLE os_references (
	card_id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	numero VARCHAR(40) NOT NULL,
	mode VARCHAR(30) NOT NULL,
	PRIMARY KEY (card_id),
	CONSTRAINT uq_os_scope UNIQUE (site_id, numero),
	FOREIGN KEY(card_id) REFERENCES cards (id),
	FOREIGN KEY(site_id) REFERENCES sites (id)
);

CREATE TABLE unlocks (
	card_id VARCHAR(36) NOT NULL,
	occurred_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	occurred_at_raw VARCHAR(40) NOT NULL,
	snapshot TEXT NOT NULL,
	recorded_by VARCHAR(36) NOT NULL,
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (card_id),
	FOREIGN KEY(card_id) REFERENCES cards (id),
	FOREIGN KEY(recorded_by) REFERENCES users (id)
);

CREATE INDEX ix_unlocks_occurred_at ON unlocks (occurred_at);

CREATE TABLE people (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	external_code VARCHAR(40),
	matricula VARCHAR(4),
	name VARCHAR(160) NOT NULL,
	name_search VARCHAR(160) NOT NULL,
	roles VARCHAR(80) NOT NULL,
	department_id VARCHAR(36),
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(department_id) REFERENCES departments (id)
);

CREATE INDEX ix_people_seq ON people (seq);

CREATE INDEX ix_people_site_matricula ON people (site_id, matricula);

CREATE INDEX ix_people_site_name ON people (site_id, name_search);
