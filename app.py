from flask import Flask, render_template

from config import Config
from core import flags
from core.registry import LAB_MODULES


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from modules.sqli import bp as sqli_lab_bp
    from modules.sqli.seed import init_db as init_sqli_lab
    from ctf.sqli import bp as target_bp
    from ctf.sqli.seed import init_db as init_ctf_data

    init_sqli_lab()
    init_ctf_data()

    app.register_blueprint(sqli_lab_bp)
    app.register_blueprint(target_bp)

    @app.context_processor
    def inject_helpers():
        return {"is_solved": flags.is_solved}

    @app.route("/")
    def index():
        return render_template("index.html", modules=LAB_MODULES)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=app.config["HOST"], port=app.config["PORT"], debug=True)
