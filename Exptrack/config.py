class Config:
    SECRET_KEY = '5791628bb0b13ce0b676cfde282ba245'
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:newSoft;@localhost/flask_exptrack'
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # To suppress a warning