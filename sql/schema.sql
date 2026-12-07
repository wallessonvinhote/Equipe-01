-- SprintFlow API — Equipe 01
-- Script de criação do banco (PostgreSQL). Executado automaticamente pelo docker-compose.
-- A API também cria as tabelas sozinha ao iniciar (Base.metadata.create_all).

CREATE TABLE IF NOT EXISTS usuarios (
	id SERIAL NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	email VARCHAR(160) NOT NULL, 
	senha_hash VARCHAR(255) NOT NULL, 
	perfil VARCHAR(20) NOT NULL, 
	criado_em TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX IF NOT EXISTS ix_usuarios_email ON usuarios (email);


CREATE TABLE IF NOT EXISTS projetos (
	id SERIAL NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	descricao TEXT, 
	dono_id INTEGER NOT NULL, 
	criado_em TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(dono_id) REFERENCES usuarios (id)
);

CREATE INDEX IF NOT EXISTS ix_projetos_dono_id ON projetos (dono_id);


CREATE TABLE IF NOT EXISTS sprints (
	id SERIAL NOT NULL, 
	projeto_id INTEGER NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	objetivo VARCHAR(255), 
	data_inicio DATE NOT NULL, 
	data_fim DATE NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(projeto_id) REFERENCES projetos (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS ix_sprints_projeto_id ON sprints (projeto_id);


CREATE TABLE IF NOT EXISTS tarefas (
	id SERIAL NOT NULL, 
	projeto_id INTEGER NOT NULL, 
	sprint_id INTEGER, 
	titulo VARCHAR(160) NOT NULL, 
	descricao TEXT, 
	status VARCHAR(20) NOT NULL, 
	prioridade VARCHAR(20) NOT NULL, 
	pontos INTEGER, 
	responsavel_id INTEGER, 
	criado_por_id INTEGER NOT NULL, 
	criado_em TIMESTAMP WITH TIME ZONE NOT NULL, 
	atualizado_em TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(projeto_id) REFERENCES projetos (id) ON DELETE CASCADE, 
	FOREIGN KEY(sprint_id) REFERENCES sprints (id) ON DELETE SET NULL, 
	FOREIGN KEY(responsavel_id) REFERENCES usuarios (id) ON DELETE SET NULL, 
	FOREIGN KEY(criado_por_id) REFERENCES usuarios (id)
);

CREATE INDEX IF NOT EXISTS ix_tarefas_sprint_id ON tarefas (sprint_id);

CREATE INDEX IF NOT EXISTS ix_tarefas_projeto_id ON tarefas (projeto_id);

