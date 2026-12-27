from datetime import datetime

from flask import jsonify


class SystemController:
    def index(self):
        return jsonify({"message": "Task Manager API", "version": "1.0"}), 200

    def health(self):
        # hora local do servidor, como o contrato sempre devolveu
        return jsonify({"status": "ok", "timestamp": str(datetime.now())}), 200
