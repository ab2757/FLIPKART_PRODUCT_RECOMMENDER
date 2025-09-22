from flask import render_template, request, Flask, Response
from prometheus_client import Counter, generate_latest

from flipkart.data_ingestion import DataIngestor
from flipkart.rag_chain import RAGChainBuilder

from dotenv import load_dotenv

load_dotenv()

REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests')

def create_app():
    app = Flask(__name__)

    vstore = DataIngestor().ingest(load_existing=True)

    rag_chain = RAGChainBuilder(vstore).build_chain()

    REQUEST_COUNT = Counter('request_count', 'Total number of requests')

    @app.route('/')
    def index():
        REQUEST_COUNT.inc()
        return render_template('index.html')

    @app.route('/get', methods=['POST'])
    def get_response():
        user_question = request.form['msg']
        session_id = request.form.get('session_id', 'default_session')

        response = rag_chain.invoke(
            {"input": user_question},
            config={"configurable": {"session_id": "user-session"}}
        )['answer']

        return response

    @app.route('/metrics')
    def metrics():
        return Response(generate_latest(), mimetype='text/plain')


    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
