# koen_api

[![python](https://img.shields.io/badge/python-3.9-blue.svg)]() [![flask](https://img.shields.io/badge/built%20with-flask-yellow.svg)](https://github.com/pallets/flask)

For live | For test
-------- | --------
???????? | ????????

----------

#### INSTALLATION

1. Install a virtual environment
    ```sh
    $ virtualenv -p python3.9 env
    ```

2. Install all packages in the `requirements.txt` file.
    ```sh
    $ env/bin/pip install -r requirements.txt
    ```

3. Apply the migration to the database
    ```sh
    $ env/bin/python migrate.py db upgrade
    ```

4. Now you can run
    ```sh
    $ env/bin/python run.py
    ```
