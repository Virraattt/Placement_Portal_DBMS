"""
MySQL Database Connection Helper using Connection Pool
"""
import mysql.connector
from mysql.connector import Error
from mysql.connector import pooling
from flask import has_request_context, g
from config import Config
import inspect

class Database:
    """MySQL database connection handler utilizing Connection Pool"""
    
    _pool = None
    
    @classmethod
    def initialize_pool(cls):
        """Initialize the connection pool"""
        if cls._pool is None:
            try:
                dbconfig = Config.MYSQL_CONFIG.copy()
                cls._pool = mysql.connector.pooling.MySQLConnectionPool(
                    pool_name="placement_db_pool",
                    pool_size=10,
                    pool_reset_session=True,
                    **dbconfig
                )
                print("[v0] MySQL connection pool initialized successfully")
            except Error as e:
                print(f"[v0] Error initializing MySQL connection pool: {e}")
                raise

    @classmethod
    def get_connection(cls):
        """Get a connection from the pool"""
        if cls._pool is None:
            cls.initialize_pool()
        try:
            return cls._pool.get_connection()
        except Error as e:
            print(f"[v0] Error getting connection from pool: {e}")
            raise
    
    @classmethod
    def close_connection(cls):
        """
        With a connection pool, individual connections are returned immediately
        after execution in the finally block. This method is kept as a no-op 
        for backward compatibility with app.teardown_appcontext.
        """
        pass
    
    @classmethod
    def execute_query(cls, query, params=None):
        """Execute SELECT query and return results"""
        
    @classmethod
    def _intercept_query(cls, query, params=None):
        if not has_request_context():
            return
            
        if not hasattr(g, 'debug_sqls'):
            g.debug_sqls = []
            
        reason = "Executing database operation"
        try:
            stack = inspect.stack()
            # Find the first caller outside of db.py
            func_name = "unknown"
            for i in range(1, len(stack)):
                frame_info = stack[i]
                # Use split to handle different OS path separators
                filename = frame_info.filename.replace('\\', '/')
                if not filename.endswith('db.py'):
                    func_name = frame_info.function
                    break
            
            # Parse basic english context
            query_upper = query.strip().upper()
            table_name = "the database"
            if " FROM " in query_upper:
                table_name = query_upper.split(" FROM ")[1].strip().split(" ")[0].replace("`", "")
            elif " INTO " in query_upper:
                table_name = query_upper.split(" INTO ")[1].strip().split(" ")[0].replace("`", "")
            elif query_upper.startswith("UPDATE "):
                table_name = query_upper.split("UPDATE ")[1].strip().split(" ")[0].replace("`", "")
            elif query_upper.startswith("CALL "):
                table_name = query_upper.split("CALL ")[1].strip().split("(")[0].replace("`", "")
            
            table_name = table_name.replace("_", " ")
            
            # Deduce what the query does
            if query_upper.startswith("SELECT COUNT"):
                action = f"Counting total records in '{table_name}'"
            elif query_upper.startswith("SELECT"):
                if "LIMIT " in query_upper and "WHERE " in query_upper:
                    action = f"Fetching filtered & paginated data from '{table_name}'"
                elif "LIMIT " in query_upper:
                    action = f"Fetching paginated data from '{table_name}'"
                elif "WHERE " in query_upper:
                    action = f"Fetching specific '{table_name}' data using filters"
                else:
                    action = f"Fetching all records from '{table_name}'"
            elif query_upper.startswith("INSERT"):
                action = f"Inserting new data into '{table_name}'"
            elif query_upper.startswith("UPDATE"):
                action = f"Saving updates to '{table_name}'"
            elif query_upper.startswith("DELETE"):
                action = f"Deleting records from '{table_name}'"
            elif query_upper.startswith("CALL"):
                action = f"Executing stored procedure '{table_name}'"
            else:
                action = "Executing database operation"
                
            # Polish function name to be nice
            if func_name and func_name not in ("<module>", "unknown"):
                func_cleaned = func_name.replace('_', ' ').title()
                reason = f"{action} — Requested by {func_cleaned}"
            else:
                reason = action
        except Exception:
            pass
            
        g.debug_sqls.append((query.strip(), params, reason))

    @classmethod
    def execute_query(cls, query, params=None):
        """Execute SELECT query and return results"""
        
        # Intercept queries to show in UI
        cls._intercept_query(query, params)
            
        connection = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            results = cursor.fetchall()
            cursor.close()
            return results
        except Error as e:
            print(f"[v0] Query execution error: {e}")
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    @classmethod
    def execute_update(cls, query, params=None):
        """Execute INSERT/UPDATE/DELETE query"""
        cls._intercept_query(query, params)
        
        connection = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            connection.commit()
            affected_rows = cursor.rowcount
            cursor.close()
            return affected_rows
        except Error as e:
            print(f"[v0] Update execution error: {e}")
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    @classmethod
    def execute_procedure(cls, proc_name, args=None):
        """Execute stored procedure"""
        cls._intercept_query(f"CALL {proc_name}", args)
        
        connection = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            if args:
                cursor.callproc(proc_name, args)
            else:
                cursor.callproc(proc_name)
            
            results = cursor.fetchall()
            connection.commit()
            cursor.close()
            return results
        except Error as e:
            print(f"[v0] Procedure execution error: {e}")
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
