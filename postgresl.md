# Самый простой способ (под пользователем postgres)
sudo -u postgres psql

# Или если у вас есть права
psql -U postgres

# С указанием базы данных
psql -U postgres -d mydatabase

# Подключение к конкретной базе
psql -U username -d database_name