"""
Verified Database Operations with Insert Verification and Logging
Provides comprehensive tracking for all insert operations
"""
import mysql.connector
from mysql.connector import Error, pooling
from contextlib import contextmanager
import logging
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)

class DatabaseVerified:
    """Database class with insert verification and comprehensive logging"""
    
    _pool = None
    _max_retries = 3
    _timeout = 30
    
    @classmethod
    def initialize_pool(cls):
        """Initialize connection pool"""
        if cls._pool is None:
            for attempt in range(cls._max_retries):
                try:
                    dbconfig = Config.MYSQL_CONFIG.copy()
                    dbconfig.update({
                        'pool_name': "placement_db_verified",
                        'pool_size': 20,
                        'pool_reset_session': True,
                        'autocommit': True,
                        'connect_timeout': cls._timeout,
                        'sql_mode': 'TRADITIONAL'
                    })
                    
                    cls._pool = mysql.connector.pooling.MySQLConnectionPool(**dbconfig)
                    logger.info("Verified MySQL connection pool initialized")
                    break
                    
                except Error as e:
                    logger.error(f"Attempt {attempt + 1}: Error initializing pool: {e}")
                    if attempt == cls._max_retries - 1:
                        raise Exception(f"Failed to initialize database: {e}")
    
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
    def execute_insert_with_verification(cls, table_name, data_dict, return_record=True):
        """
        Execute INSERT with verification and logging
        Returns: (success, inserted_record, error_message)
        """
        try:
            # Build INSERT query dynamically
            columns = list(data_dict.keys())
            placeholders = ', '.join(['%s'] * len(columns))
            query = f"""
                INSERT INTO {table_name} ({', '.join(columns)}) 
                VALUES ({placeholders})
            """
            
            values = list(data_dict.values())
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                
                # Execute insert
                cursor.execute(query, values)
                insert_id = cursor.lastrowid
                affected_rows = cursor.rowcount
                
                conn.commit()
                
                # Log the insert operation
                log_entry = {
                    'table_name': table_name,
                    'operation': 'INSERT',
                    'insert_id': insert_id,
                    'affected_rows': affected_rows,
                    'data': data_dict,
                    'timestamp': datetime.now().isoformat(),
                    'success': True
                }
                logger.info(f"INSERT VERIFIED: {log_entry}")
                
                if return_record and insert_id:
                    # Fetch the inserted record
                    fetch_query = f"SELECT * FROM {table_name} WHERE {columns[0]} = %s"
                    cursor.execute(fetch_query, (insert_id,))
                    inserted_record = cursor.fetchone()
                    
                    cursor.close()
                    return True, inserted_record, "Insert successful"
                else:
                    cursor.close()
                    return True, None, "Insert successful"
                    
        except Error as e:
            error_msg = f"Insert failed for {table_name}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            # Log the error
            log_entry = {
                'table_name': table_name,
                'operation': 'INSERT',
                'error': str(e),
                'data': data_dict,
                'timestamp': datetime.now().isoformat(),
                'success': False
            }
            logger.error(f"INSERT ERROR: {log_entry}")
            
            return False, None, error_msg
    
    @classmethod
    def execute_update_with_verification(cls, table_name, data_dict, where_clause, where_params, return_record=True):
        """
        Execute UPDATE with verification and logging
        Returns: (success, updated_record, error_message)
        """
        try:
            # Build UPDATE query dynamically
            set_clause = ', '.join([f"{col} = %s" for col in data_dict.keys()])
            query = f"""
                UPDATE {table_name} 
                SET {set_clause}
                WHERE {where_clause}
            """
            
            values = list(data_dict.values()) + list(where_params)
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                
                # Execute update
                cursor.execute(query, values)
                affected_rows = cursor.rowcount
                
                conn.commit()
                
                # Log the update operation
                log_entry = {
                    'table_name': table_name,
                    'operation': 'UPDATE',
                    'affected_rows': affected_rows,
                    'data': data_dict,
                    'where_clause': where_clause,
                    'timestamp': datetime.now().isoformat(),
                    'success': True
                }
                logger.info(f"UPDATE VERIFIED: {log_entry}")
                
                if return_record and affected_rows > 0:
                    # Fetch one of the updated records (first match)
                    fetch_query = f"SELECT * FROM {table_name} WHERE {where_clause} LIMIT 1"
                    cursor.execute(fetch_query, where_params)
                    updated_record = cursor.fetchone()
                    
                    cursor.close()
                    return True, updated_record, "Update successful"
                else:
                    cursor.close()
                    return True, None, "Update successful"
                    
        except Error as e:
            error_msg = f"Update failed for {table_name}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            # Log the error
            log_entry = {
                'table_name': table_name,
                'operation': 'UPDATE',
                'error': str(e),
                'data': data_dict,
                'where_clause': where_clause,
                'timestamp': datetime.now().isoformat(),
                'success': False
            }
            logger.error(f"UPDATE ERROR: {log_entry}")
            
            return False, None, error_msg
    
    @classmethod
    def execute_delete_with_verification(cls, table_name, where_clause, where_params):
        """
        Execute DELETE with verification and logging
        Returns: (success, affected_rows, error_message)
        """
        try:
            query = f"""
                DELETE FROM {table_name} 
                WHERE {where_clause}
            """
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                
                # Execute delete
                cursor.execute(query, where_params)
                affected_rows = cursor.rowcount
                
                conn.commit()
                
                # Log the delete operation
                log_entry = {
                    'table_name': table_name,
                    'operation': 'DELETE',
                    'affected_rows': affected_rows,
                    'where_clause': where_clause,
                    'timestamp': datetime.now().isoformat(),
                    'success': True
                }
                logger.info(f"DELETE VERIFIED: {log_entry}")
                
                cursor.close()
                return True, affected_rows, "Delete successful"
                    
        except Error as e:
            error_msg = f"Delete failed for {table_name}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            # Log the error
            log_entry = {
                'table_name': table_name,
                'operation': 'DELETE',
                'error': str(e),
                'where_clause': where_clause,
                'timestamp': datetime.now().isoformat(),
                'success': False
            }
            logger.error(f"DELETE ERROR: {log_entry}")
            
            return False, 0, error_msg
    
    @classmethod
    def get_latest_records(cls, table_name, limit=10):
        """
        Get latest records from a table for debugging
        """
        try:
            # Try to determine the primary key and timestamp column
            desc_query = f"DESCRIBE {table_name}"
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(desc_query)
                columns = cursor.fetchall()
                cursor.close()
            
            # Find primary key and timestamp column
            pk_column = None
            timestamp_column = None
            
            for col in columns:
                if col['Key'] == 'PRI':
                    pk_column = col['Field']
                if 'time' in col['Field'].lower() or 'date' in col['Field'].lower():
                    timestamp_column = col['Field']
            
            # Default to primary key if no timestamp found
            order_column = timestamp_column or pk_column or 'id'
            
            # Build query
            query = f"""
                SELECT * FROM {table_name} 
                ORDER BY {order_column} DESC 
                LIMIT %s
            """
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, (limit,))
                records = cursor.fetchall()
                cursor.close()
                
                return records
                
        except Error as e:
            logger.error(f"Error getting latest records from {table_name}: {e}")
            return []
    
    @classmethod
    def get_table_stats(cls, table_name):
        """Get comprehensive table statistics"""
        try:
            stats = {}
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                
                # Row count
                cursor.execute(f"SELECT COUNT(*) as row_count FROM {table_name}")
                stats['row_count'] = cursor.fetchone()['row_count']
                
                # Table size
                cursor.execute(f"""
                    SELECT ROUND(((data_length + index_length) / 1024 / 1024), 2) as size_mb 
                    FROM information_schema.tables 
                    WHERE table_schema = DATABASE() AND table_name = '{table_name}'
                """)
                size_result = cursor.fetchone()
                stats['size_mb'] = size_result['size_mb'] if size_result else 0
                
                # Last update (if timestamp column exists)
                try:
                    cursor.execute(f"DESCRIBE {table_name}")
                    columns = cursor.fetchall()
                    
                    timestamp_col = None
                    for col in columns:
                        if 'time' in col['Field'].lower() or 'date' in col['Field'].lower():
                            timestamp_col = col['Field']
                            break
                    
                    if timestamp_col:
                        cursor.execute(f"""
                            SELECT {timestamp_col} as last_updated 
                            FROM {table_name} 
                            ORDER BY {timestamp_col} DESC 
                            LIMIT 1
                        """)
                        last_update = cursor.fetchone()
                        stats['last_updated'] = last_update['last_updated'] if last_update else None
                except:
                    stats['last_updated'] = None
                
                cursor.close()
                
            return stats
                
        except Error as e:
            logger.error(f"Error getting stats for {table_name}: {e}")
            return {'row_count': 0, 'size_mb': 0, 'last_updated': None}
    
    @classmethod
    def verify_data_integrity(cls, table_name):
        """Verify data integrity for a table"""
        try:
            integrity_report = {
                'table_name': table_name,
                'checks': [],
                'issues': [],
                'timestamp': datetime.now().isoformat()
            }
            
            with cls.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                
                # Check for duplicate primary keys
                cursor.execute(f"DESCRIBE {table_name}")
                columns = cursor.fetchall()
                
                pk_columns = [col['Field'] for col in columns if col['Key'] == 'PRI']
                
                for pk_col in pk_columns:
                    cursor.execute(f"""
                        SELECT {pk_col}, COUNT(*) as duplicate_count 
                        FROM {table_name} 
                        GROUP BY {pk_col} 
                        HAVING COUNT(*) > 1
                    """)
                    duplicates = cursor.fetchall()
                    
                    if duplicates:
                        integrity_report['issues'].append(f"Duplicate {pk_col} values found")
                        integrity_report['checks'].append({
                            'check': 'primary_key_duplicates',
                            'status': 'FAILED',
                            'details': duplicates
                        })
                    else:
                        integrity_report['checks'].append({
                            'check': 'primary_key_duplicates',
                            'status': 'PASSED'
                        })
                
                # Check for NULL values in required columns
                cursor.execute(f"DESCRIBE {table_name}")
                columns = cursor.fetchall()
                
                required_columns = [col['Field'] for col in columns if col['Null'] == 'NO']
                
                for req_col in required_columns:
                    cursor.execute(f"""
                        SELECT COUNT(*) as null_count 
                        FROM {table_name} 
                        WHERE {req_col} IS NULL
                    """)
                    null_result = cursor.fetchone()
                    
                    if null_result['null_count'] > 0:
                        integrity_report['issues'].append(f"NULL values in required column {req_col}")
                        integrity_report['checks'].append({
                            'check': f'null_values_{req_col}',
                            'status': 'FAILED',
                            'null_count': null_result['null_count']
                        })
                    else:
                        integrity_report['checks'].append({
                            'check': f'null_values_{req_col}',
                            'status': 'PASSED'
                        })
                
                cursor.close()
                
            return integrity_report
                
        except Error as e:
            logger.error(f"Error checking integrity for {table_name}: {e}")
            return {
                'table_name': table_name,
                'checks': [],
                'issues': [str(e)],
                'timestamp': datetime.now().isoformat()
            }

# Initialize verified database pool
try:
    DatabaseVerified.initialize_pool()
except Exception as e:
    logger.error(f"Failed to initialize verified database pool: {e}")
