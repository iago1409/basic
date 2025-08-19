
-- Worker Data Table
CREATE TABLE worker_data (
    cpf VARCHAR(11) PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    data_nascimento DATE NOT NULL
);

-- Event Data Table
CREATE TABLE event_data (
    id SERIAL PRIMARY KEY,
    lawsuit_number VARCHAR(50) NOT NULL,
    decision_date DATE NOT NULL,
    amount_due NUMERIC(15, 2) NOT NULL,
    worker_cpf VARCHAR(11) REFERENCES worker_data(cpf) ON DELETE CASCADE
);

-- Periods Table
CREATE TABLE periods (
    id SERIAL PRIMARY KEY,
    perRef VARCHAR(7) NOT NULL,
    vrBcCpMensal NUMERIC(15, 2) NOT NULL,
    vrBcCp13 NUMERIC(15, 2),
    grauExp INTEGER,
    vrBcFGTSProcTrab NUMERIC(15, 2),
    event_id INTEGER REFERENCES event_data(id) ON DELETE CASCADE
);

-- Audit Logs Table
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    action VARCHAR(50) NOT NULL,
    details TEXT
);
