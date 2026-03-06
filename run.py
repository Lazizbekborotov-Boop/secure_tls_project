import ssl
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8443,
        reload=False,
        ssl_keyfile="certs/server/server.key.pem",
        ssl_certfile="certs/server/server.cert.pem",
        ssl_ca_certs="certs/rootCA/rootCA.cert.pem",
        ssl_cert_reqs=ssl.CERT_REQUIRED,
    )