-- Maximo Lock · criação dos objetos do banco central (Microsoft SQL Server)
-- Gerado em 15/12/2026 a partir dos modelos do servidor (backend/maximolock/infra/models_catalog.py e
-- models_cards.py, SQLAlchemy 2.1.9), que correspondem às migrations 0001 e 0002. Contém 22 tabelas e os índices.
-- Datas: UTC sem fuso (o app converte). JSON: texto. Identificadores: UUID em texto de 36 caracteres.
-- Sem dados: os usuários e cadastros entram pelo seed (MAXIMOLOCK_SEED_PASSWORD) e pela importação na administração web.
-- Versão para a migração futura (próximos passos da apresentação). NÃO é usada pelo código atual, que só fala SQLite
-- (ADR-025): para adotá-la será preciso trocar o driver e o tratamento de conexão (db.py) e testar. Não foi executado
-- em um servidor SQL Server. Textos longos e JSON usam NVARCHAR(MAX); datas, DATETIME2(6).

CREATE TABLE audit_events (
	id BIGINT NOT NULL IDENTITY,
	resource_id VARCHAR(36) NOT NULL,
	actor_id VARCHAR(36) NULL,
	device_id VARCHAR(36) NULL,
	action VARCHAR(40) NOT NULL,
	before NVARCHAR(MAX) NULL,
	after NVARCHAR(MAX) NULL,
	reason NVARCHAR(500) NULL,
	event_at VARCHAR(40) NULL,
	received_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (id)
);
GO

CREATE INDEX ix_audit_events_resource_id ON audit_events (resource_id);
GO

CREATE TABLE conflicts (
	id VARCHAR(36) NOT NULL,
	card_id VARCHAR(36) NOT NULL,
	event_id VARCHAR(36) NOT NULL,
	reason VARCHAR(40) NOT NULL,
	server_version INTEGER NULL,
	client_base_version INTEGER NOT NULL,
	client_envelope NVARCHAR(MAX) NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	status VARCHAR(20) NOT NULL,
	decision VARCHAR(30) NULL,
	decision_reason NVARCHAR(500) NULL,
	decided_by VARCHAR(36) NULL,
	created_at DATETIME2(6) NOT NULL,
	decided_at DATETIME2(6) NULL,
	PRIMARY KEY (id)
);
GO

CREATE INDEX ix_conflicts_card_id ON conflicts (card_id);
GO

CREATE TABLE counters (
	name VARCHAR(40) NOT NULL,
	value BIGINT NOT NULL,
	PRIMARY KEY (name)
);
GO

CREATE TABLE inbox (
	event_id VARCHAR(36) NOT NULL,
	content_hash VARCHAR(64) NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	result NVARCHAR(MAX) NOT NULL,
	received_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (event_id)
);
GO

CREATE TABLE quarantine (
	event_id VARCHAR(36) NOT NULL,
	reason VARCHAR(40) NOT NULL,
	envelope NVARCHAR(MAX) NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36) NULL,
	status VARCHAR(20) NOT NULL,
	received_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (event_id)
);
GO

CREATE TABLE sites (
	id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	name NVARCHAR(120) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (code)
);
GO

CREATE TABLE users (
	id VARCHAR(36) NOT NULL,
	login VARCHAR(60) NOT NULL,
	display_name NVARCHAR(120) NOT NULL,
	password_hash VARCHAR(200) NOT NULL,
	role VARCHAR(20) NOT NULL,
	active BIT NOT NULL,
	failed_attempts INTEGER NOT NULL,
	locked_until DATETIME2(6) NULL,
	created_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (login)
);
GO

CREATE TABLE card_events (
	id VARCHAR(36) NOT NULL,
	card_id VARCHAR(36) NOT NULL,
	type VARCHAR(30) NOT NULL,
	base_version INTEGER NOT NULL,
	result_version INTEGER NOT NULL,
	occurred_at_raw VARCHAR(40) NOT NULL,
	received_at DATETIME2(6) NOT NULL,
	actor_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36) NULL,
	channel VARCHAR(20) NOT NULL,
	payload NVARCHAR(MAX) NOT NULL,
	content_hash VARCHAR(64) NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(actor_id) REFERENCES users (id)
);
GO

CREATE INDEX ix_card_events_seq ON card_events (seq);
GO

CREATE INDEX ix_events_card_version ON card_events (card_id, result_version);
GO

CREATE TABLE cards (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	card_type VARCHAR(20) NOT NULL,
	serial VARCHAR(40) NOT NULL,
	serie VARCHAR(20) NOT NULL,
	model VARCHAR(40) NOT NULL,
	prototype BIT NOT NULL,
	doc_state VARCHAR(30) NOT NULL,
	version INTEGER NOT NULL,
	opened_at DATETIME2(6) NOT NULL,
	opened_at_raw VARCHAR(40) NOT NULL,
	tag_code VARCHAR(60) NOT NULL,
	tag_level VARCHAR(20) NULL,
	tag_id VARCHAR(36) NULL,
	department_label NVARCHAR(160) NULL,
	snapshot NVARCHAR(MAX) NOT NULL,
	pending_fields NVARCHAR(MAX) NOT NULL,
	created_by VARCHAR(36) NOT NULL,
	source_channel VARCHAR(20) NOT NULL,
	clock_flag BIT NOT NULL,
	baixa_confirmada_em DATETIME2(6) NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_card_scope UNIQUE (site_id, card_type, serie, serial),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(created_by) REFERENCES users (id)
);
GO

CREATE INDEX ix_cards_seq ON cards (seq);
GO

CREATE INDEX ix_cards_state ON cards (doc_state);
GO

CREATE INDEX ix_cards_tag ON cards (site_id, tag_code);
GO

CREATE TABLE cost_centers (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	description NVARCHAR(160) NOT NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, code),
	FOREIGN KEY(site_id) REFERENCES sites (id)
);
GO

CREATE INDEX ix_cost_centers_seq ON cost_centers (seq);
GO

CREATE TABLE devices (
	id VARCHAR(36) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	platform VARCHAR(20) NOT NULL,
	app_version VARCHAR(40) NULL,
	revoked BIT NOT NULL,
	last_contact_at DATETIME2(6) NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id)
);
GO

CREATE TABLE proposals (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	kind VARCHAR(20) NOT NULL,
	value NVARCHAR(200) NOT NULL,
	details NVARCHAR(MAX) NULL,
	created_by VARCHAR(36) NOT NULL,
	created_at DATETIME2(6) NOT NULL,
	status VARCHAR(20) NOT NULL,
	official_id VARCHAR(36) NULL,
	decision_reason NVARCHAR(500) NULL,
	decided_by VARCHAR(36) NULL,
	decided_at DATETIME2(6) NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(created_by) REFERENCES users (id),
	FOREIGN KEY(decided_by) REFERENCES users (id)
);
GO

CREATE INDEX ix_proposals_seq ON proposals (seq);
GO

CREATE TABLE recognition_jobs (
	id VARCHAR(36) NOT NULL,
	owner_id VARCHAR(36) NOT NULL,
	idempotency_key VARCHAR(64) NOT NULL,
	upload_key VARCHAR(80) NOT NULL,
	sha256 VARCHAR(64) NOT NULL,
	mime VARCHAR(40) NOT NULL,
	status VARCHAR(20) NOT NULL,
	model_version VARCHAR(80) NULL,
	result NVARCHAR(MAX) NULL,
	error VARCHAR(80) NULL,
	created_at DATETIME2(6) NOT NULL,
	started_at DATETIME2(6) NULL,
	finished_at DATETIME2(6) NULL,
	expires_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_job_owner_key UNIQUE (owner_id, idempotency_key),
	FOREIGN KEY(owner_id) REFERENCES users (id)
);
GO

CREATE INDEX ix_jobs_status ON recognition_jobs (status);
GO

CREATE TABLE tag_targets (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	tag VARCHAR(60) NOT NULL,
	tag_search VARCHAR(60) NOT NULL,
	level VARCHAR(20) NULL,
	parent_id VARCHAR(36) NULL,
	description NVARCHAR(200) NOT NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, tag_search),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(parent_id) REFERENCES tag_targets (id)
);
GO

CREATE INDEX ix_tag_site_level ON tag_targets (site_id, level);
GO

CREATE INDEX ix_tag_targets_parent_id ON tag_targets (parent_id);
GO

CREATE INDEX ix_tag_targets_seq ON tag_targets (seq);
GO

CREATE TABLE user_sites (
	user_id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	PRIMARY KEY (user_id, site_id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(site_id) REFERENCES sites (id)
);
GO

CREATE TABLE auth_sessions (
	id VARCHAR(36) NOT NULL,
	token_hash VARCHAR(64) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	channel VARCHAR(20) NOT NULL,
	device_id VARCHAR(36) NULL,
	csrf_token VARCHAR(64) NOT NULL,
	created_at DATETIME2(6) NOT NULL,
	expires_at DATETIME2(6) NOT NULL,
	revoked_at DATETIME2(6) NULL,
	PRIMARY KEY (id),
	UNIQUE (token_hash),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(device_id) REFERENCES devices (id)
);
GO

CREATE TABLE departments (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	code VARCHAR(40) NOT NULL,
	name NVARCHAR(160) NOT NULL,
	cost_center_id VARCHAR(36) NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (site_id, code),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(cost_center_id) REFERENCES cost_centers (id)
);
GO

CREATE INDEX ix_departments_seq ON departments (seq);
GO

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
	received_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(card_id) REFERENCES cards (id),
	FOREIGN KEY(uploaded_by) REFERENCES users (id)
);
GO

CREATE INDEX ix_evidence_card_phase ON evidences (card_id, phase);
GO

CREATE TABLE offline_grants (
	id VARCHAR(36) NOT NULL,
	user_id VARCHAR(36) NOT NULL,
	device_id VARCHAR(36) NOT NULL,
	issued_at DATETIME2(6) NOT NULL,
	expires_at DATETIME2(6) NOT NULL,
	revoked BIT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(device_id) REFERENCES devices (id)
);
GO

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
GO

CREATE TABLE unlocks (
	card_id VARCHAR(36) NOT NULL,
	occurred_at DATETIME2(6) NOT NULL,
	occurred_at_raw VARCHAR(40) NOT NULL,
	snapshot NVARCHAR(MAX) NOT NULL,
	recorded_by VARCHAR(36) NOT NULL,
	received_at DATETIME2(6) NOT NULL,
	PRIMARY KEY (card_id),
	FOREIGN KEY(card_id) REFERENCES cards (id),
	FOREIGN KEY(recorded_by) REFERENCES users (id)
);
GO

CREATE INDEX ix_unlocks_occurred_at ON unlocks (occurred_at);
GO

CREATE TABLE people (
	id VARCHAR(36) NOT NULL,
	site_id VARCHAR(36) NOT NULL,
	external_code VARCHAR(40) NULL,
	matricula VARCHAR(4) NULL,
	name NVARCHAR(160) NOT NULL,
	name_search NVARCHAR(160) NOT NULL,
	roles VARCHAR(80) NOT NULL,
	department_id VARCHAR(36) NULL,
	status VARCHAR(20) NOT NULL,
	version INTEGER NOT NULL,
	seq BIGINT NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(site_id) REFERENCES sites (id),
	FOREIGN KEY(department_id) REFERENCES departments (id)
);
GO

CREATE INDEX ix_people_seq ON people (seq);
GO

CREATE INDEX ix_people_site_matricula ON people (site_id, matricula);
GO

CREATE INDEX ix_people_site_name ON people (site_id, name_search);
GO
