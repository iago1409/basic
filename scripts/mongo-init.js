db = db.getSiblingDB('esocial_db');
db.createUser({
    user: 'esocial_user',
    pwd: 'esocial_password',
    roles: [
        {
            role: 'readWrite',
            db: 'esocial_db'
        }
    ]
});

// Create indexes for better performance
db.workers.createIndex({ "cpf": 1 }, { unique: true });
db.workers.createIndex({ "email": 1 });
db.events.createIndex({ "worker_id": 1 });
db.events.createIndex({ "event_type": 1 });
db.events.createIndex({ "status": 1 });
db.events.createIndex({ "created_at": 1 });
db.batches.createIndex({ "status": 1 });
db.batches.createIndex({ "created_at": 1 });
db.queries.createIndex({ "cpf": 1 });
db.queries.createIndex({ "created_at": 1 });

print('Database initialization completed successfully');