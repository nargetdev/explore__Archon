import zenoh
import json
import os
import time

ROUTER = os.environ.get("ZENOH_ROUTER_ENDPOINT", "tcp/localhost:7447")


def multiply(A, B):
    return A * B


def main():
    conf = zenoh.Config()
    conf.insert_json5("connect/endpoints", json.dumps([ROUTER]))
    session = zenoh.open(conf)

    def on_query(query):
        try:
            params = json.loads(query.payload.to_bytes())
            result = multiply(params["A"], params["B"])
            query.reply(
                query.key_expr,
                json.dumps({"result": result}).encode(),
            )
        except Exception as e:
            query.reply_err(str(e).encode())

    queryable = session.declare_queryable("archon/calculator/multiply", on_query)

    try:
        while True:
            time.sleep(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
