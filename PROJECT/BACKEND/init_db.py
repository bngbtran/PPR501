# init_db.py
"""
Database Initialization Script
"""
import logging
from app.database import init_db, engine
from sqlalchemy import text

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)
    print()
    
    try:
        # Test connection
        logger.info("Testing database connection...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            logger.info(f"Connected to: {version[:50]}...")
        
        print()
        
        # Initialize database and create tables
        logger.info("Initializing database and creating tables...")
        init_db()
        
        print()
        print("=" * 60)
        print("Database initialization completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

if __name__ == "__main__":
    main()
