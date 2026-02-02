# migrate.py
from playhouse.migrate import SqliteMigrator, migrate
from peewee import IntegerField
from db import LogEntry, db

def run_migration():
    migrator = SqliteMigrator(db)
    
    migrate(
        migrator.add_column('logs', 'upvotes', IntegerField(default=0)),
        migrator.add_column('logs', 'downvotes', IntegerField(default=0))
    )

    print("Migration completed successfully.")

if __name__ == "__main__":
    run_migration()
