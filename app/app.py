import time, random, threading, logging, json
from datetime import datetime
from flask import Flask, jsonify, request, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"timestamp": datetime.utcnow().isoformat()+"Z",
            "level": record.levelname, "service": "demo-app", "message": record.getMessage()})

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
log = logging.getLogger("demo-app")
app = Flask(__name__)

REQUEST_COUNT = Counter("demo_app_requests_total","Total requests",["method","endpoint","status"])
REQUEST_LAT   = Histogram("demo_app_request_duration_seconds","Latency",["endpoint"],buckets=[.01,.05,.1,.25,.5,1,2.5,5])
ERROR_COUNT   = Counter("demo_app_errors_total","Errors",["type"])
ACTIVE_USERS  = Gauge("demo_app_active_users","Active users")
ORDER_COUNT   = Counter("demo_app_orders_total","Orders",["status"])

@app.before_request
def start_timer(): request.start_time = time.time()

@app.after_request
def record(response):
    if request.path=="/metrics": return response
    lat=time.time()-getattr(request,"start_time",time.time())
    REQUEST_COUNT.labels(method=request.method,endpoint=request.path,status=response.status_code).inc()
    REQUEST_LAT.labels(endpoint=request.path).observe(lat)
    return response

@app.route("/health")
def health(): return jsonify({"status":"ok"})

@app.route("/")
def index(): log.info("Homepage"); return jsonify({"message":"HomeLab Monitor","version":"1.0.0"})

@app.route("/api/orders",methods=["GET"])
def orders():
    time.sleep(random.uniform(.002,.08))
    ORDER_COUNT.labels(status="fetched").inc()
    log.info("Orders fetched")
    return jsonify({"orders":random.randint(10,500)})

@app.route("/api/orders",methods=["POST"])
def create():
    if random.random()<.08:
        ERROR_COUNT.labels(type="validation").inc()
        log.error("Validation failed")
        return jsonify({"error":"Validation failed"}),400
    ORDER_COUNT.labels(status="created").inc()
    log.info("Order created")
    return jsonify({"order_id":random.randint(1000,9999)}),201

@app.route("/api/users/<int:uid>")
def user(uid):
    if uid>9000:
        ERROR_COUNT.labels(type="not_found").inc()
        log.warning(f"User {uid} not found")
        return jsonify({"error":"Not found"}),404
    return jsonify({"id":uid,"active":True})

@app.route("/api/slow")
def slow():
    time.sleep(random.uniform(1.5,4))
    log.warning("Slow response")
    return jsonify({"message":"slow"})

@app.route("/api/crash")
def crash():
    ERROR_COUNT.labels(type="crash").inc()
    log.error("Crash triggered")
    return jsonify({"error":"500"}),500

@app.route("/metrics")
def metrics(): return Response(generate_latest(),mimetype=CONTENT_TYPE_LATEST)

def simulate():
    eps=[("/","GET"),("/api/orders","GET"),("/api/orders","POST"),
         ("/api/users/1","GET"),("/api/users/9999","GET"),("/api/slow","GET")]
    while True:
        try:
            ACTIVE_USERS.set(max(10,min(150,ACTIVE_USERS._value.get()+random.uniform(-5,8))))
            ep,m=random.choice(eps)
            lat=random.uniform(1.5,4) if "slow" in ep else random.uniform(.01,.3)
            st=500 if random.random()<.05 else (404 if "9999" in ep else 200)
            if st==500: ERROR_COUNT.labels(type="simulated").inc(); log.error(f"500 on {ep}")
            REQUEST_COUNT.labels(method=m,endpoint=ep,status=st).inc()
            REQUEST_LAT.labels(endpoint=ep).observe(lat)
            if random.random()<.03: log.warning("Memory pressure")
            if random.random()<.01: log.error("DB pool exhausted")
            time.sleep(random.uniform(.5,2.5))
        except Exception as e: log.error(f"Sim error: {e}"); time.sleep(5)

if __name__=="__main__":
    log.info("Starting on :5000")
    threading.Thread(target=simulate,daemon=True).start()
    app.run(host="0.0.0.0",port=5000)
