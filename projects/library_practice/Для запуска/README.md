Для сдачи откройте основную папку и приложите tasks.py, queries.txt,
task5.txt и results.sqlite3. В форме укажите свой учебный логин и вариант 31323.

Для повторного запуска заполните .env в папке «Для запуска».
В PowerShell из основной папки выполните:

py -m venv '.\Для запуска\.venv'
& '.\Для запуска\.venv\Scripts\python.exe' -m pip install -r '.\Для запуска\requirements.txt'
& '.\Для запуска\.venv\Scripts\python.exe' .\tasks.py
