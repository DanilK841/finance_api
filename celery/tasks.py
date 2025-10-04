from celery import Celery

app = Celery('hello', broker='redis://localhost:6380/0')

@app.task
def hello():
    return 'hello world'

hello.delay()