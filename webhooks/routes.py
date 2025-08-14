from flask import Blueprint, request, jsonify, abort
from app.config import TRUSTED_WAZUH_IP
from app.send_script import execute_test_script

webhook_bp = Blueprint('webhook', __name__)


@webhook_bp.before_request
def limit_remote_addr():
    if request.remote_addr not in TRUSTED_WAZUH_IP:
        abort(403)  

@webhook_bp.route('/alert', methods=['POST','GET'])
def wazuh_alert():
    try:
        data = request.json
        print("Received Wazuh alert data:", data)
        
        return jsonify({
            "status": "success",
            "message": "Webhook data received successfully"
        }), 200
    except Exception as e:
        print("❌ Error handling Wazuh data:", e)
        return jsonify({
            "status": "error",
            "message": f"Exception: {str(e)}"
        }), 500


@webhook_bp.route('/execute-test-script', methods=['GET'])
def execute_test():
    try:
        res = execute_test_script()
        return jsonify({
            "status": "success",
            "message": "Test script executed successfully",
            "response": res.text,
            "status_code": res.status_code
        }), 200
    except Exception as e:
        print("❌ Error handling Wazuh data:", e)
        return jsonify({
            "status": "error",
            "message": f"Exception: {str(e)}"
        }), 500

