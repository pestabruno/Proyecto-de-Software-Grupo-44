from minio import Minio


class Storage:

    def __init__(self, app=None):
        self._client = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        '''Inicia el cliente de minio y lo ajusta al contexto de la app'''
        minio_server = app.config.get("MINIO_SERVER")
        access_key = app.config.get("MINIO_ACCESS_KEY")
        secret_key = app.config.get("MINIO_SECRET_KEY")
        secure = app.config.get("MINIO_SECURE")

        self._client = Minio(
            minio_server,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure)

        app.storage = self._client

        return app

    @property
    def client(self):
        '''Devuelve el cliente de minio'''
        return self._client

    @client.setter
    def client(self, value):
        '''setea el cliente de minio'''
        self._client = value


storage = Storage()
