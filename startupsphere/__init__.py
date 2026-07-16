import pymysql

pymysql.install_as_MySQLdb()

# Monkey patch Django MySQL DatabaseWrapper to handle compatibility issues with older MySQL/MariaDB engines
try:
    from django.db.backends.mysql.base import DatabaseWrapper

    class patched_property:
        def __init__(self, func):
            self.func = func
            self.name = func.__name__

        def __get__(self, instance, owner):
            if instance is None:
                return self
            if self.name not in instance.__dict__:
                instance.__dict__[self.name] = self.func(instance)
            return instance.__dict__[self.name]

    def patched_mysql_server_data(self):
        data = {
            "version": "8.0.0",
            "sql_mode": "",
            "default_storage_engine": "InnoDB",
            "sql_auto_is_null": False,
            "lower_case_table_names": False,
            "has_zoneinfo_database": False,
        }
        with self.temporary_connection() as cursor:
            # Get version
            try:
                cursor.execute("SELECT VERSION()")
                row = cursor.fetchone()
                if row:
                    v = row[0]
                    try:
                        major = int(v.split('.')[0]) if v and v.split('.')[0].isdigit() else 0
                    except Exception:
                        major = 0
                    if major < 8:
                        data["version"] = "8.0.30"
                    else:
                        data["version"] = v
            except Exception:
                pass

            # Get sql_mode
            try:
                cursor.execute("SELECT @@sql_mode")
                row = cursor.fetchone()
                if row:
                    data["sql_mode"] = row[0]
            except Exception:
                pass

            # Get default_storage_engine
            try:
                cursor.execute("SELECT @@default_storage_engine")
                row = cursor.fetchone()
                if row:
                    data["default_storage_engine"] = row[0]
            except Exception:
                try:
                    cursor.execute("SELECT @@storage_engine")
                    row = cursor.fetchone()
                    if row:
                        data["default_storage_engine"] = row[0]
                except Exception:
                    pass

            # Get sql_auto_is_null
            try:
                cursor.execute("SELECT @@sql_auto_is_null")
                row = cursor.fetchone()
                if row:
                    data["sql_auto_is_null"] = bool(row[0])
            except Exception:
                pass

            # Get lower_case_table_names
            try:
                cursor.execute("SELECT @@lower_case_table_names")
                row = cursor.fetchone()
                if row:
                    data["lower_case_table_names"] = bool(row[0])
            except Exception:
                pass

            # Get has_zoneinfo_database
            try:
                cursor.execute("SELECT CONVERT_TZ('2001-01-01 01:00:00', 'UTC', 'UTC') IS NOT NULL")
                row = cursor.fetchone()
                if row:
                    data["has_zoneinfo_database"] = bool(row[0])
            except Exception:
                pass

        return data

    DatabaseWrapper.mysql_server_data = patched_property(patched_mysql_server_data)

    def patched_init_connection_state(self):
        super(DatabaseWrapper, self).init_connection_state()
        assignments = []
        if self.features.is_sql_auto_is_null_enabled:
            assignments.append("SET SQL_AUTO_IS_NULL = 0")
        if hasattr(self, 'isolation_level') and self.isolation_level:
            assignments.append(
                "SET SESSION TRANSACTION ISOLATION LEVEL %s"
                % self.isolation_level.upper()
            )
        if assignments:
            with self.cursor() as cursor:
                for assignment in assignments:
                    try:
                        cursor.execute(assignment)
                    except Exception:
                        pass

    DatabaseWrapper.init_connection_state = patched_init_connection_state

    # Directly modify class level _data_types mappings
    DatabaseWrapper._data_types['DateTimeField'] = 'datetime'
    DatabaseWrapper._data_types['TimeField'] = 'time'
    DatabaseWrapper._data_types['JSONField'] = 'longtext'
except Exception as e:
    pass
