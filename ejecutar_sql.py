import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import json

with open('config.json', 'r') as f:
    config = json.load(f)

PG_CONFIG = config['postgres']

with open('amigos_db.sql', 'r', encoding='utf-8') as f:
    sql_script = f.read()

sql_script = sql_script.replace('\\c red_social_db;', '')

lines = sql_script.split('\n')
cleaned_lines = []
for line in lines:
    if line.strip().startswith('--'):
        continue
    cleaned_lines.append(line)

sql_script = '\n'.join(cleaned_lines)

commands = []
current_command = []
in_dollar_quote = False
dollar_count = 0

for line in sql_script.split('\n'):
    line_stripped = line.strip()
    if not line_stripped:
        continue

    if '$$' in line:
        dollar_count += line.count('$$')
        in_dollar_quote = (dollar_count % 2 == 1)

    current_command.append(line)

    if line_stripped.endswith(';') and not in_dollar_quote:
        full_command = '\n'.join(current_command).strip()
        if full_command and not full_command.startswith('DROP DATABASE') and not full_command.startswith('CREATE DATABASE'):
            commands.append(full_command)
        current_command = []
        dollar_count = 0

print("=== Ejecutando Script SQL ===\n")

try:
    conn = psycopg2.connect(
        dbname='postgres',
        user=PG_CONFIG['user'],
        password=PG_CONFIG['password'],
        host=PG_CONFIG['host']
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    cursor.execute("SELECT 1 FROM pg_database WHERE datname='red_social_db'")
    db_exists = cursor.fetchone()

    if not db_exists:
        print("1. Creando base de datos red_social_db...")
        cursor.execute("CREATE DATABASE red_social_db;")
        print("   ✓ Base de datos creada")
    else:
        print("1. Base de datos red_social_db ya existe")
        print("   ✓ Usando base de datos existente")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Error: {e}")
    exit(1)

try:
    conn = psycopg2.connect(
        dbname='red_social_db',
        user=PG_CONFIG['user'],
        password=PG_CONFIG['password'],
        host=PG_CONFIG['host']
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    print("2. Ejecutando comandos SQL...")
    for i, command in enumerate(commands, 1):
        try:
            cursor.execute(command)
            command_upper = command.upper()
            if 'CREATE TABLE' in command_upper:
                table_name = command.split('CREATE TABLE')[1].split('(')[0].strip()
                print(f"   ✓ Tabla: {table_name}")
            elif 'ALTER TABLE' in command_upper:
                print(f"   ✓ Restricción añadida")
            elif 'INSERT INTO' in command_upper:
                table_name = command.split('INSERT INTO')[1].split('(')[0].strip()
                print(f"   ✓ Datos: {table_name}")
            elif 'CREATE OR REPLACE PROCEDURE' in command_upper:
                proc_name = command.split('PROCEDURE')[1].split('(')[0].strip()
                print(f"   ✓ Procedimiento: {proc_name}")
            elif 'CREATE OR REPLACE VIEW' in command_upper:
                view_name = command.split('VIEW')[1].split('AS')[0].strip()
                print(f"   ✓ Vista: {view_name}")
        except Exception as e:
            if 'already exists' in str(e) or 'ya existe' in str(e):
                pass
            elif 'duplicate key' in str(e) or 'clave duplicada' in str(e):
                pass
            else:
                print(f"   ✗ Error: {e}")

    cursor.close()
    conn.close()

    print("\n✓ Base de datos lista")

except Exception as e:
    print(f"Error: {e}")
    exit(1)

