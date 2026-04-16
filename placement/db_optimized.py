"""
Optimized Database Helper with enhanced error handling and connection management
"""
import mysql.connector
from mysql.connector import Error, pooling
from contextlib import contextmanager
import logging
from config import Config

logger = logging.getLogger(__name__)

class DatabaseOptimized:
    """Optimized MySQL database connection handler with better error handling"""
    
    _pool = None
    _max_retries = 3
    _timeout = 30
    
    @classmethod
    def initialize_pool(cls):
        """Initialize connection pool with retry logic"""
        if cls._pool is None:
            for attempt in range(cls._max_retries):
                try:
                    dbconfig = Config.MYSQL_CONFIG.copy()
                    dbconfig.update({
                        'pool_name': "placement_db_pool_optimized",
                        'pool_size': 20,  # Increased pool size
                        'pool_reset_session': True,
                        'autocommit': True,
                        'connect_timeout': cls._timeout,
                        'sql_mode': 'TRADITIONAL'  # Avoid strict mode issues
                    })
                    
                    cls._pool = mysql.connector.pooling.MySQLConnectionPool(**dbconfig)
                    logger.info("Optimized MySQL connection pool initialized successfully")
                    break
                    
                except Error as e:
                    logger.error(f"Attempt {attempt + 1}: Error initializing connection pool: {e}")
                    if attempt == cls._max_retries - 1:
                        raise Exception(f"Failed to initialize database after {cls._max_retries} attempts: {e}")
    
    @classmethod
    @contextmanager
    def get_connection(cls):
        """Context manager for database connections"""
        if cls._pool is None:
            cls.initialize_pool()
        
        connection = None
        try:
            connection = cls._pool.get_connection()
            if not connection.is_connected():
                connection.reconnect(attempts=3, delay=1)
            yield connection
        except Error as e:
            logger.error(f"Error getting database connection: {e}")
            raise
        finally:
            if connection and connection.is_connected():
                try:
                    connection.close()
                except Error as e:
                    logger.warning(f"Error closing connection: {e}")
    
    @classmethod
    def execute_query_safe(cls, query, params=None, fetch_all=True):
        """Execute SELECT query with comprehensive error handling"""
        if not query.strip():
            raise ValueError("Empty query not allowed")
        
        last_error = None
        for attempt in range(cls._max_retries):
            try:
                with cls.get_connection() as conn:
                    cursor = conn.cursor(dictionary=True)
                    
                    # Set timeout for query
                    cursor.execute(f"SET SESSION max_execution_time={cls._timeout}")
                    
                    if params:
                        cursor.execute(query, params)
                    else:
                        cursor.execute(query)
                    
                    if fetch_all:
                        result = cursor.fetchall()
                    else:
                        result = cursor.fetchone()
                    
                    cursor.close()
                    return result
                    
            except Error as e:
                last_error = e
                logger.warning(f"Query attempt {attempt + 1} failed: {e}")
                if attempt < cls._max_retries - 1:
                    continue
                else:
                    logger.error(f"Query failed after {cls._max_retries} attempts: {query[:100]}... Error: {e}")
                    raise
        
        raise Exception(f"Database query failed: {last_error}")
    
    @classmethod
    def execute_update_safe(cls, query, params=None):
        """Execute INSERT/UPDATE/DELETE with comprehensive error handling"""
        if not query.strip():
            raise ValueError("Empty query not allowed")
        
        last_error = None
        for attempt in range(cls._max_retries):
            try:
                with cls.get_connection() as conn:
                    cursor = conn.cursor()
                    
                    if params:
                        affected_rows = cursor.execute(query, params)
                    else:
                        affected_rows = cursor.execute(query)
                    
                    conn.commit()
                    cursor.close()
                    return affected_rows
                    
            except Error as e:
                last_error = e
                logger.warning(f"Update attempt {attempt + 1} failed: {e}")
                if attempt < cls._max_retries - 1:
                    continue
                else:
                    logger.error(f"Update failed after {cls._max_retries} attempts: {query[:100]}... Error: {e}")
                    raise
        
        raise Exception(f"Database update failed: {last_error}")
    
    @classmethod
    def execute_batch_insert(cls, table_name, data_list, batch_size=1000):
        """Execute batch INSERT with multiple values"""
        if not data_list:
            return 0
        
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                
                # Build batch query
                columns = list(data_list[0].keys())
                placeholders = ', '.join(['%s'] * len(columns))
                columns_str = ', '.join(columns)
                
                query = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"
                
                # Execute in batches
                total_inserted = 0
                for i in range(0, len(data_list), batch_size):
                    batch = data_list[i:i + batch_size]
                    values = [tuple(row[col] for col in columns) for row in batch]
                    
                    cursor.executemany(query, values)
                    total_inserted += len(batch)
                    
                    # Commit each batch
                    conn.commit()
                    logger.info(f"Inserted batch of {len(batch)} records into {table_name}")
                
                cursor.close()
                return total_inserted
                
        except Error as e:
            logger.error(f"Batch insert failed for {table_name}: {e}")
            raise
    
    @classmethod
    def check_connection(cls):
        """Check if database is accessible"""
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                cursor.close()
                return result[0] == 1
        except Exception as e:
            logger.error(f"Database connection check failed: {e}")
            return False
    
    @classmethod
    def get_table_stats(cls, table_name):
        """Get basic statistics for a table"""
        try:
            # Get row count
            count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
            count_result = cls.execute_query_safe(count_query)
            
            # Get table size (approximate)
            size_query = f"""
                SELECT ROUND(((data_length + index_length) / 1024 / 1024), 2) as size_mb 
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() AND table_name = '{table_name}'
            """
            size_result = cls.execute_query_safe(size_query)
            
            return {
                'row_count': count_result[0]['row_count'] if count_result else 0,
                'size_mb': size_result[0]['size_mb'] if size_result else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting stats for {table_name}: {e}")
            return {'row_count': 0, 'size_mb': 0}

# Initialize the optimized pool on import
try:
    DatabaseOptimized.initialize_pool()
except Exception as e:
    logger.error(f"Failed to initialize optimized database pool: {e}")
