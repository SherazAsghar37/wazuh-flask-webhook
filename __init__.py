from flask import Flask

def create_app():
    app = Flask(__name__)
    
    from app.webhooks.routes import webhook_bp 
    # app.register_blueprint(webhook_bp,url_prefix='/api')
    app.register_blueprint(webhook_bp,url_prefix='/wazuh-data')
    
    return app